# SPDX-License-Identifier: MIT

# Author: Boris Resnick
# Created: 2026-03-18
# Description: Metamodel DSL loader

from collections.abc import Iterable
from pathlib import Path
from typing import TYPE_CHECKING
import logging as lg

from lark import Lark, Transformer, indenter

from syntagmax.errors import ConfigurationError
from syntagmax.id_utils import count_num_macros

if TYPE_CHECKING:
    from syntagmax.config import InputRecord

#: Version of the structure returned by :func:`metamodel_to_dict` (embedding API).
SCHEMA_VERSION = 1


class DSLTransformer(Transformer):
    def artifact(self, children):
        # children[0] is ARTIFACT token, children[1] is name
        # We need to allow multiple rules for the same attribute name
        attrs = {}
        for c in children[2:]:
            if isinstance(c, dict) and 'name' in c:
                name = c['name']
                if name not in attrs:
                    attrs[name] = []
                attrs[name].append(c)
        return {'type': 'artifact', 'artifact_name': str(children[1]), 'attributes': attrs}

    def rule(self, children):
        # Handle the "attribute" rule
        # rule: "attribute" name "is" PRESENCE [MULTIPLE] type [condition] _NL
        if hasattr(children[0], 'type') and children[0].type in ('WORD', 'IDENTIFIER'):
            # children: name, presence, (multiple_token | None), type_info, [condition]
            name = str(children[0])
            presence = str(children[1])
            multiple = children[2] is not None
            type_info = children[3]
            condition = children[4] if len(children) > 4 else None
            return {
                'name': name,
                'presence': presence,
                'multiple': multiple,
                'type_info': type_info,
                'condition': condition,
                'id_rule': False,
            }
        # Handle the "id" rule
        else:
            # children: type_info, [schema]
            schema = children[1] if len(children) > 1 and children[1] is not None else None
            return {
                'name': 'id',
                'presence': 'mandatory',
                'multiple': False,
                'type_info': children[0],
                'schema': schema,
                'id_rule': True,
            }

    def condition(self, children):
        # condition: "if" [NOT] anchor
        negated = False
        anchor = None
        for child in children:
            if hasattr(child, 'type') and child.type == 'NOT':
                negated = True
            else:
                anchor = str(child)
        return {'anchor': anchor, 'negated': negated}

    def anchor(self, children):
        return str(children[0])

    def trace(self, children):
        # trace: "trace" "from" name "to" target_list "is" PRESENCE ["via" TRACE_MODE] [condition] _NL
        # children: source, targets, presence, [mode], [condition]

        mode = 'timestamp'
        condition = None

        presence = str(children[2])

        if len(children) > 3:
            # children[3] could be TRACE_MODE or condition
            if isinstance(children[3], dict) and 'anchor' in children[3]:
                condition = children[3]
            elif children[3] is not None:
                mode = str(children[3])

        if len(children) > 4 and children[4] is not None:
            condition = children[4]

        return {
            'type': 'trace',
            'source': str(children[0]),
            'targets': children[1],
            'presence': presence,
            'mode': mode,
            'condition': condition,
        }

    def target_list(self, children):
        return [str(c) for c in children]

    def unquoted_items(self, children):
        return ''.join(map(str, children))

    def quoted_items(self, children):
        # We need to strip the quotes if they were included by the rule?
        # quoted_items: "\"" (QUOTED_PART | placeholder | invalid_placeholder)* "\""
        # The children will be only the items inside the quotes because "\"" are literal strings in the rule.
        return ''.join(map(str, children))

    def PLACEHOLDER(self, token):
        return str(token)

    def INVALID_PLACEHOLDER(self, token):
        raise ValueError(f'Invalid placeholder: {token}')

    def type_string(self, _):
        return {'type': 'string'}

    def type_integer(self, _):
        return {'type': 'integer'}

    def type_date(self, _):
        return {'type': 'date'}

    def type_boolean(self, children):
        if children and children[0] is not None:
            return {'type': 'boolean', 'custom_values': children[0]}
        return {'type': 'boolean'}

    def boolean_values(self, children):
        # children: TRUE_KW, value+, FALSE_KW, value+
        true_list = []
        false_list = []
        target = None
        for c in children:
            if hasattr(c, 'type'):
                if c.type == 'TRUE_KW':
                    target = true_list
                    continue
                elif c.type == 'FALSE_KW':
                    target = false_list
                    continue
            if target is not None:
                true_list.append(str(c).strip('"')) if target is true_list else false_list.append(str(c).strip('"'))
        return {'true': true_list, 'false': false_list}

    def type_reference(self, children):
        to_parent = len(children) > 0 and children[0] is not None
        return {'type': 'reference', 'to_parent': to_parent}

    def type_enum(self, values):
        # values are now clean strings because of ?value
        return {'type': 'enum', 'allowed': [str(v).strip('"') for v in values]}

    def start(self, items):
        # filter out any leading/trailing _NL tokens
        return [i for i in items if isinstance(i, dict)]


class DSLIndenter(indenter.Indenter):
    NL_type = '_NL'
    OPEN_PAREN_types = []
    CLOSE_PAREN_types = []
    INDENT_type = '_INDENT'
    DEDENT_type = '_DEDENT'
    tab_len = 4


_TRUTHY_CACHE = {}


def _precompute_truthy_values(metamodel: dict):
    m_id = id(metamodel)
    artifacts = metamodel.get('artifacts', {})
    for atype, atype_def in artifacts.items():
        attributes = atype_def.get('attributes', {})
        for attr_name, rules in attributes.items():
            if isinstance(rules, dict):
                rules = [rules]

            truthy = {'true', 'yes', '1'}
            for rule in rules:
                type_info = rule.get('type_info', {})
                if type_info.get('type') == 'boolean' and 'custom_values' in type_info:
                    truthy = {v.lower() for v in type_info['custom_values']['true']}
                    break
            _TRUTHY_CACHE[(m_id, atype, attr_name)] = truthy


def load_metamodel(model_filename: Path, errors, validate=True):
    try:
        grammar = (Path(__file__).parent / 'metamodel.lark').read_text()
        lg.debug(f'Using model grammar:\n{grammar}')
        parser = Lark(grammar, parser='lalr', postlex=DSLIndenter())
        lg.info(f'Read metamodel from {model_filename}')
        metamodel_text = model_filename.read_text(encoding='utf-8')
        lg.debug(f'Using model text:\n{metamodel_text}')
        tree = parser.parse(metamodel_text)
        metamodel = DSLTransformer().transform(tree)
    except Exception as e:
        errors.append(f'Error loading metamodel: {e}')

    if errors:
        raise ConfigurationError(errors)

    artifact_defs = {a['artifact_name']: a for a in metamodel if a['type'] == 'artifact'}
    trace_rules = {}

    for t in metamodel:
        if t['type'] == 'trace':
            source = t['source']
            if source not in trace_rules:
                trace_rules[source] = []
            trace_rules[source].append(t)

    metamodel = {'artifacts': artifact_defs, 'traces': trace_rules}

    if validate:
        validate_metamodel(metamodel, errors)
        if errors:
            raise ConfigurationError(errors)

    _precompute_truthy_values(metamodel)

    return metamodel


def validate_metamodel(metamodel: dict, errors: list[str]):
    for artifact_def in metamodel['artifacts'].values():
        attributes = artifact_def['attributes']  # name -> list of rules
        artifact_name = artifact_def['artifact_name']

        for attr_name, rules in attributes.items():
            for rule in rules:
                # Forbid definitions of "regular" attributes named 'id'.
                if attr_name == 'id' and not rule.get('id_rule', False):
                    errors.append(f"Artifact '{artifact_name}' has a regular attribute named 'id'. Use 'id is ...' instead.")

                # Check condition's anchor
                condition = rule.get('condition')
                if condition:
                    anchor_name = condition['anchor']
                    # Requirement: the attribute shall be boolean
                    # Requirement: the attribute shall not be conditional
                    # If it's boolean, its type_info['type'] is 'boolean'

                    if anchor_name not in attributes:
                        errors.append(f"Artifact '{artifact_name}' has rule for '{attr_name}' with unknown anchor '{anchor_name}'")
                    else:
                        anchor_rules = attributes[anchor_name]
                        # Must have at least one rule that is boolean AND not conditional
                        found_valid_anchor = False
                        for ar in anchor_rules:
                            if ar.get('type_info', {}).get('type') == 'boolean' and ar.get('condition') is None:
                                found_valid_anchor = True
                                break

                        if not found_valid_anchor:
                            errors.append(
                                f"Artifact '{artifact_name}' has rule for '{attr_name}'"
                                f" with invalid anchor '{anchor_name}': must be a non-conditional boolean attribute"
                            )

        # id must have at least one mandatory rule (usually only one)
        id_rules = attributes.get('id', [])
        if not id_rules:
            errors.append(f"Artifact '{artifact_name}' is missing an id attribute")
        else:
            has_mandatory_id = any(r.get('presence') == 'mandatory' and r.get('condition') is None for r in id_rules)
            if not has_mandatory_id:
                errors.append(f"Artifact '{artifact_name}' id attribute is not mandatory (or is conditional)")

            # Validate {num} macro count in id schemas
            for rule in id_rules:
                schema = rule.get('schema')
                if schema and count_num_macros(schema) > 1:
                    errors.append(f"Artifact '{artifact_name}' has id schema '{schema}' with multiple {{num}} macros (only one allowed)")

        # contents must have at least one mandatory rule
        contents_rules = attributes.get('contents', [])
        if not contents_rules:
            errors.append(f"Artifact '{artifact_name}' is missing a contents attribute")
        else:
            has_mandatory_contents = any(r.get('presence') == 'mandatory' and r.get('condition') is None for r in contents_rules)
            if not has_mandatory_contents:
                errors.append(f"Artifact '{artifact_name}' contents attribute is not mandatory (or is conditional)")

    # Validate traces
    for source_atype, rules in metamodel['traces'].items():
        for rule in rules:
            condition = rule.get('condition')
            if condition:
                anchor_name = condition['anchor']
                if source_atype not in metamodel['artifacts']:
                    # Source atype unknown? Should have been caught by target_list or similar if we checked that.
                    continue

                source_attrs = metamodel['artifacts'][source_atype]['attributes']
                if anchor_name not in source_attrs:
                    errors.append(f"Trace from '{source_atype}' has unknown anchor '{anchor_name}'")
                else:
                    anchor_rules = source_attrs[anchor_name]
                    found_valid_anchor = False
                    for ar in anchor_rules:
                        if ar.get('type_info', {}).get('type') == 'boolean' and ar.get('condition') is None:
                            found_valid_anchor = True
                            break
                    if not found_valid_anchor:
                        errors.append(f"Trace from '{source_atype}' has invalid anchor '{anchor_name}': must be a non-conditional boolean attribute")


# --- Shared condition evaluation helpers ---


def evaluate_condition(artifact_fields: dict, atype: str, condition: dict | None, metamodel: dict) -> bool:
    """Evaluate a metamodel condition against an artifact's fields.

    Returns True if the condition holds (or if no condition is present).
    This is the shared implementation used by the validator (analyse.py).

    (The publish pipeline does not evaluate conditions.)


    Args:
        artifact_fields: The artifact's field dict (e.g., artifact.fields).
        atype: The artifact type name (e.g., 'REQ').
        condition: The condition dict with 'anchor' and 'negated' keys, or None.
        metamodel: The parsed metamodel dict with 'artifacts' and 'traces' keys.
    """
    if not condition:
        return True

    anchor_name = condition['anchor']
    negated = condition['negated']

    value = artifact_fields.get(anchor_name)
    if value is None:
        res = False
    elif isinstance(value, bool):
        # OPTIMIZATION: Bypasses string coercion, lowercasing, and set membership
        # check when the attribute value is already parsed as a boolean.
        res = value
    else:
        cache_key = (id(metamodel), atype, anchor_name)
        if cache_key in _TRUTHY_CACHE:
            truthy = _TRUTHY_CACHE[cache_key]
        else:
            # Default truthy values for boolean evaluation
            truthy = {'true', 'yes', '1'}

            # Use custom truthy values if defined in the metamodel
            artifacts = metamodel.get('artifacts', {})
            atype_def = artifacts.get(atype)
            if atype_def:
                anchor_rules = atype_def.get('attributes', {}).get(anchor_name, [])
                if isinstance(anchor_rules, dict):
                    anchor_rules = [anchor_rules]

                for rule in anchor_rules:
                    type_info = rule.get('type_info', {})
                    if type_info.get('type') == 'boolean' and 'custom_values' in type_info:
                        truthy = {v.lower() for v in type_info['custom_values']['true']}
                        break
            _TRUTHY_CACHE[cache_key] = truthy

        if isinstance(value, list):
            res = len(value) > 0
        elif isinstance(value, str) and value.strip() == '':
            res = False
        else:
            res = str(value).lower() in truthy

    return not res if negated else res


def is_attribute_mandatory(attr_name: str, atype: str, metamodel: dict | None) -> bool:
    """Determine whether a named attribute is mandatory for a given artifact type.

    Returns True if any rule for the attribute has presence == 'mandatory'.
    Conditions are not evaluated here — condition evaluation belongs to the
    analyze pipeline only.

    Args:
        attr_name: The attribute name to check.
        atype: The artifact type name.
        metamodel: The parsed metamodel dict, or None if unavailable.
    """
    if not metamodel:
        return False

    artifacts = metamodel.get('artifacts', {})
    atype_def = artifacts.get(atype)
    if not atype_def:
        return False

    rules = atype_def.get('attributes', {}).get(attr_name, [])
    if isinstance(rules, dict):
        rules = [rules]

    for rule in rules:
        if rule.get('presence') == 'mandatory':
            return True

    return False


# --- Export to a JSON-serializable structure (embedding API) ---

_BUILTIN_ATTRIBUTES = ('id', 'contents')


def _condition_to_dict(condition: dict | None) -> dict | None:
    if not condition:
        return None
    return {'anchor': condition.get('anchor'), 'negated': bool(condition.get('negated', False))}


def _type_keys(rule: dict) -> dict:
    """Type-specific keys of a single rule (fresh containers, optional keys omitted)."""
    type_info = rule.get('type_info') or {}
    attr_type = type_info.get('type', 'string')
    keys: dict = {'type': attr_type}

    if attr_type == 'enum':
        keys['values'] = [str(v) for v in type_info.get('allowed', type_info.get('values', []))]
    elif attr_type == 'boolean' and type_info.get('custom_values'):
        custom = type_info['custom_values']
        keys['custom_values'] = {'true': list(custom.get('true', [])), 'false': list(custom.get('false', []))}
    elif attr_type == 'reference':
        keys['to_parent'] = bool(type_info.get('to_parent', False))

    if rule.get('id_rule') and rule.get('schema'):
        keys['schema'] = str(rule['schema'])

    return keys


def _attribute_to_dict(name: str, rules: list[dict]) -> dict:
    entry: dict = {'name': name}
    entry.update(_type_keys(rules[0]))
    entry['mandatory'] = any(r.get('presence') == 'mandatory' for r in rules)
    entry['multiple'] = any(bool(r.get('multiple', False)) for r in rules)
    entry['builtin'] = name in _BUILTIN_ATTRIBUTES

    if len(rules) > 1 or any(r.get('condition') for r in rules):
        entry['rules'] = [
            {
                **_type_keys(r),
                'mandatory': r.get('presence') == 'mandatory',
                'multiple': bool(r.get('multiple', False)),
                'condition': _condition_to_dict(r.get('condition')),
            }
            for r in rules
        ]

    return entry


def _marker_for(atype: str, input_records: Iterable['InputRecord']) -> str | None:
    for record in input_records:
        if record.driver == 'obsidian' and record.default_atype == atype:
            return record.marker
    return None


def metamodel_to_dict(metamodel: dict | None, input_records: Iterable['InputRecord'] = ()) -> dict:
    """Serialise the in-memory metamodel into a JSON-serializable, versioned dict.

    Pure and side-effect free: every container in the result is freshly built, so
    callers may mutate it without affecting ``metamodel``. Tolerates the implicit
    TASK metamodel injected by ``inject_task_metamodel`` (no ``artifact_name``,
    ``'values'`` instead of ``'allowed'``, no ``condition``/``id_rule`` keys).
    """
    records = list(input_records)
    result: dict = {'schema_version': SCHEMA_VERSION, 'artifact_types': []}
    if not metamodel:
        return result

    traces = metamodel.get('traces') or {}

    for atype, atype_def in (metamodel.get('artifacts') or {}).items():
        attributes = []
        for name, rules in (atype_def.get('attributes') or {}).items():
            rule_list = [rules] if isinstance(rules, dict) else list(rules)
            if not rule_list:
                continue
            attributes.append(_attribute_to_dict(name, rule_list))

        parents = []
        for trace in traces.get(atype, []):
            for target in trace.get('targets', []):
                parents.append(
                    {
                        'atype': str(target),
                        'relation': 'trace',
                        'mandatory': trace.get('presence') == 'mandatory',
                        'mode': trace.get('mode', 'timestamp'),
                        'condition': _condition_to_dict(trace.get('condition')),
                    }
                )

        result['artifact_types'].append(
            {
                'atype': atype,
                'marker': _marker_for(atype, records),
                'attributes': attributes,
                'parents': parents,
            }
        )

    return result
