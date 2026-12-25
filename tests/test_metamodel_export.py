# SPDX-License-Identifier: MIT

# Author: Boris Resnick
# Created: 2026-12-25
# Description: Tests for the JSON-serializable metamodel export (metamodel_to_dict).

import json
from types import SimpleNamespace

from syntagmax.metamodel import SCHEMA_VERSION, load_metamodel, metamodel_to_dict
from syntagmax.tasks import IMPLICIT_TASK_METAMODEL

DSL = """\
artifact SYS:
    id is string as SYS-{num:3}
    attribute contents is mandatory string
    attribute title is optional string

artifact REQ:
    id is string
    attribute status is optional enum [draft, approved]
    attribute derived is optional boolean [true: yes, y, false: no]
    attribute flag is optional boolean
    attribute version is optional integer
    attribute due is optional date
    attribute tag is optional multiple string
    attribute parent is optional multiple reference to parent
    attribute related is optional reference
    attribute justification is mandatory string if derived
    attribute justification is optional string if not derived
    attribute contents is mandatory string

trace from REQ to SYS or SRC is mandatory via commit
"""


def _load(tmp_path, text=DSL):
    path = tmp_path / 'project.syntagmax'
    path.write_text(text, encoding='utf-8')
    return load_metamodel(path, [])


def _attrs(result, atype):
    entry = next(t for t in result['artifact_types'] if t['atype'] == atype)
    return {a['name']: a for a in entry['attributes']}


def test_empty_forms():
    expected = {'schema_version': SCHEMA_VERSION, 'artifact_types': []}
    assert metamodel_to_dict(None) == expected
    assert metamodel_to_dict({}) == expected
    assert metamodel_to_dict({'artifacts': {}, 'traces': {}}) == expected


def test_json_round_trip_and_order(tmp_path):
    result = metamodel_to_dict(_load(tmp_path))
    assert json.loads(json.dumps(result)) == result
    assert result['schema_version'] == 1
    assert [t['atype'] for t in result['artifact_types']] == ['SYS', 'REQ']
    assert [a['name'] for a in result['artifact_types'][0]['attributes']] == ['id', 'contents', 'title']
    assert [a['name'] for a in result['artifact_types'][1]['attributes']][:3] == ['id', 'status', 'derived']


def test_builtin_flags_and_id_schema(tmp_path):
    attrs = _attrs(metamodel_to_dict(_load(tmp_path)), 'SYS')
    assert attrs['id']['builtin'] is True
    assert attrs['id']['mandatory'] is True
    assert attrs['id']['schema'] == 'SYS-{num:3}'
    assert attrs['contents']['builtin'] is True
    assert attrs['title']['builtin'] is False
    assert 'schema' not in attrs['title']
    assert 'rules' not in attrs['title']


def test_type_specific_keys(tmp_path):
    attrs = _attrs(metamodel_to_dict(_load(tmp_path)), 'REQ')
    assert attrs['status']['type'] == 'enum'
    assert attrs['status']['values'] == ['draft', 'approved']
    assert attrs['status']['mandatory'] is False
    assert attrs['derived']['type'] == 'boolean'
    assert attrs['derived']['custom_values'] == {'true': ['yes', 'y'], 'false': ['no']}
    assert 'custom_values' not in attrs['flag']
    assert attrs['version']['type'] == 'integer'
    assert attrs['due']['type'] == 'date'
    assert attrs['tag']['multiple'] is True
    assert attrs['parent']['type'] == 'reference'
    assert attrs['parent']['to_parent'] is True
    assert attrs['related']['to_parent'] is False
    assert 'values' not in attrs['version']


def test_conditional_and_repeated_rules(tmp_path):
    attrs = _attrs(metamodel_to_dict(_load(tmp_path)), 'REQ')
    just = attrs['justification']
    assert just['mandatory'] is True  # any rule mandatory
    assert [r['mandatory'] for r in just['rules']] == [True, False]
    assert just['rules'][0]['condition'] == {'anchor': 'derived', 'negated': False}
    assert just['rules'][1]['condition'] == {'anchor': 'derived', 'negated': True}
    assert 'rules' not in attrs['status']


def test_trace_parents(tmp_path):
    result = metamodel_to_dict(_load(tmp_path))
    req = next(t for t in result['artifact_types'] if t['atype'] == 'REQ')
    sys_type = next(t for t in result['artifact_types'] if t['atype'] == 'SYS')
    assert [p['atype'] for p in req['parents']] == ['SYS', 'SRC']
    assert all(p['relation'] == 'trace' and p['mandatory'] is True and p['mode'] == 'commit' for p in req['parents'])
    assert req['parents'][0]['condition'] is None
    assert sys_type['parents'] == []


def test_marker_from_first_obsidian_record(tmp_path):
    records = [
        SimpleNamespace(driver='sidecar', default_atype='SYS', marker='IGNORED'),
        SimpleNamespace(driver='obsidian', default_atype='SYS', marker='SYSM'),
        SimpleNamespace(driver='obsidian', default_atype='SYS', marker='OTHER'),
        SimpleNamespace(driver='text', default_atype='REQ', marker='TXT'),
    ]
    result = metamodel_to_dict(_load(tmp_path), records)
    markers = {t['atype']: t['marker'] for t in result['artifact_types']}
    assert markers == {'SYS': 'SYSM', 'REQ': None}


def test_injected_task_metamodel_is_tolerated():
    metamodel = {'artifacts': {'TASK': IMPLICIT_TASK_METAMODEL}, 'traces': {}}
    result = metamodel_to_dict(metamodel)
    attrs = _attrs(result, 'TASK')
    assert attrs['status']['values'] == ['open', 'closed']
    assert attrs['id']['builtin'] is True
    json.dumps(result)


def test_result_does_not_alias_source(tmp_path):
    metamodel = _load(tmp_path)
    first = metamodel_to_dict(metamodel)
    snapshot = json.loads(json.dumps(first))

    attrs = _attrs(first, 'REQ')
    attrs['status']['values'].append('mutated')
    attrs['derived']['custom_values']['true'].append('mutated')
    attrs['justification']['rules'][0]['condition']['anchor'] = 'mutated'
    first['artifact_types'][1]['parents'][0]['atype'] = 'mutated'
    first['artifact_types'].clear()

    assert metamodel_to_dict(metamodel) == snapshot
    assert metamodel['artifacts']['REQ']['attributes']['status'][0]['type_info']['allowed'] == ['draft', 'approved']
