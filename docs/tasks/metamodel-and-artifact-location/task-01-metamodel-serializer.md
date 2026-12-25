---
generated-by: "Split Tasks"
source: docs/specs/metamodel-and-artifact-location.md
generated-at: 2026-12-25T11:30:00+02:00
inputs-ready: false
completed: false
status: not-started
---

# Task 01: Metamodel serializer

- [ ] **Completion**
- **Source spec**: `docs/specs/metamodel-and-artifact-location.md`
- **Depends on**: `None`
- **Blocks**: `task-02-session-metamodel.md`
- **Parallelism**: `Safe with task-03-inclusive-end-line.md, task-04-location-view-capabilities.md`

## Objective
Implement the pure function `metamodel_to_dict(metamodel, input_records)` that turns the in-memory metamodel dict into the JSON-serializable, versioned structure defined by the spec (R1-R11).

## Scope & Traceability
- **Requirements / acceptance criteria**: R1-R11; seed criteria 1 and 2.
- **Testing & risk strategy items**: serializer unit tests; no-aliasing; TASK-type tolerance (critique E1/E2/E7); order preservation.
- **Out of scope**: `Session.metamodel()` wiring (task 02), docs (task 05), any change to `tasks.py` or the DSL grammar.

## Implementation Guidance
- **Files to create or modify**:
  - `src/syntagmax/metamodel.py`: add `SCHEMA_VERSION = 1` and `metamodel_to_dict(metamodel: dict | None, input_records: Iterable[InputRecord] = ()) -> dict`. Import `InputRecord` only under `TYPE_CHECKING` to avoid a cycle with `config.py` (config imports metamodel); import `Iterable` from `collections.abc` and `TYPE_CHECKING` from `typing`. `metamodel.py` has no `from __future__ import annotations`, so either add it at the top of the module or quote the annotation as `Iterable['InputRecord']`; otherwise import raises `NameError`.
  - `tests/test_metamodel_export.py`: new.
- **Data/API behaviour**:
  - `metamodel` is `None` or has no `artifacts`: return `{'schema_version': 1, 'artifact_types': []}`.
  - Iterate `metamodel['artifacts'].items()` in insertion order. Use the dict key as `atype` (injected TASK entries have no `artifact_name`).
  - For each attribute name (insertion order), `rules = value if list else [value]` (a dict is tolerated, as in `is_attribute_mandatory`). Entry keys: `name`, `type` (first rule's `type_info['type']`), `mandatory` (any rule `presence == 'mandatory'`), `multiple` (any rule `multiple`), `builtin` (`name in ('id', 'contents')`).
  - Type-specific keys from the first rule's `type_info`: `values` for enum = `list(type_info.get('allowed', type_info.get('values', [])))`; `custom_values` = `{'true': list, 'false': list}` copy for boolean with `custom_values`; `to_parent` (bool) for reference; `schema` for an `id` rule with a non-empty `schema`. Omit absent optional keys; never emit `None` for them.
  - `rules` is added only when `len(rules) > 1` or any rule has a non-`None` `condition`. Each item: `type`, `mandatory`, `multiple`, the same type-specific keys, and `condition` (`{'anchor', 'negated'}` copy or `None`).
  - `parents`: for each trace rule in `metamodel.get('traces', {}).get(atype, [])` in order, for each target in `rule['targets']`: `{'atype': target, 'relation': 'trace', 'mandatory': rule['presence'] == 'mandatory', 'mode': rule.get('mode', 'timestamp'), 'condition': copy or None}`.
  - `marker`: first record in `input_records` with `record.driver == 'obsidian'` and `record.default_atype == atype` gives `record.marker`; otherwise `None`. Key always present.
  - Build every container fresh (copy lists/dicts); never return references into `metamodel`.
- **Established patterns to follow**: `is_attribute_mandatory` in `src/syntagmax/metamodel.py` (dict-or-list tolerance, `.get` access); single quotes; SPDX header on the new test file as in `tests/test_metamodel.py`.
- **Constraints and non-goals**: do not call `json.dumps` in the function; do not emit `name`, range, or `relation: 'reference'` entries; do not touch `_TRUTHY_CACHE`.

## Verification Requirements
- **Automated tests** (`tests/test_metamodel_export.py`, using `load_metamodel` on a `tmp_path` DSL file and hand-built dicts):
  - one DSL covering string, integer, date, boolean (with and without `true ... false ...` custom values), reference (with and without `to parent`), enum, `multiple`, `id ... as <schema>`; assert type-specific keys exactly and absence of unrelated keys.
  - order: attribute and type order equals declaration order; `id` and `contents` have `builtin: True`, others `False`.
  - conditional + repeated rules: `mandatory` follows "any rule mandatory"; `rules` present with correct `condition`; absent for a simple attribute.
  - `trace from X to A or B is mandatory via commit` yields two `parents` entries with `mandatory`, `mode == 'commit'`.
  - `marker`: build `InputRecord`-like stand-ins (use `SimpleNamespace(driver=..., default_atype=..., marker=...)`); first obsidian match wins; sidecar/text records ignored; unmatched type gives `None`.
  - `None` and `{}` metamodel return the empty form.
  - injected `IMPLICIT_TASK_METAMODEL` (import from `syntagmax.tasks`) serializes with `status.values == ['open', 'closed']` and does not raise.
  - `json.dumps(result)` succeeds; mutating nested lists (`values`, `custom_values['true']`) and a `condition` dict in the result leaves a second call's output and the source metamodel unchanged.
- **Manual / integration checks**: none beyond the demo.
- **Risk coverage**: aliasing, schema drift of injected types, ordering.
- **Demo command**: `uv run pytest tests/test_metamodel_export.py -q`
- **Expected result**: all tests pass; `uv run ruff check src tests` is clean.

## Handoff Notes
Task 02 calls `metamodel_to_dict(self._config.metamodel, self._config.input_records())`. The function must stay import-cycle free.
