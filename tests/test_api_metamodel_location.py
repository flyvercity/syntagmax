# SPDX-License-Identifier: MIT

# Author: Boris Resnick
# Created: 2026-12-25
# Description: Tests for Session.metamodel() and ArtifactView.location in the embedding API.

import copy
import json
import re
import shutil
from pathlib import Path

from syntagmax import api, extract
from syntagmax.artifact import NotebookLocation
from syntagmax.extractors.extractor import Extractor
from syntagmax.extractors.obsidian import ObsidianExtractor
from syntagmax.metamodel import load_metamodel

EXAMPLES = Path(__file__).parents[1] / 'example'
EXAMPLE_CONFIG = EXAMPLES / 'obsidian-driver' / '.syntagmax' / 'config.toml'
EXAMPLE_DSL = EXAMPLE_CONFIG.parent / 'project.syntagmax'
SIMPLE_MD_CONFIG = EXAMPLES / 'simple-markdown-demo' / '.syntagmax' / 'config.toml'

MULTI = """# Multi

[REQ]
first body
[id] REQ-901

prose between
[REQ]
second body
[id] REQ-902
```yaml
attrs:
  status: draft
```
## Heading
[REQ]
third body
[id] REQ-903
# Next heading
[REQ]
last body
[id] REQ-904"""

MULTI_EXPECTED = {
    'REQ-901': (3, 5),
    'REQ-902': (8, 14),
    'REQ-903': (16, 18),
    'REQ-904': (20, 22),
}


def _session(config=EXAMPLE_CONFIG) -> api.Session:
    return api.open_project(config, options=api.Options(no_git=True))


def _copy_project(tmp_path: Path) -> Path:
    dest = tmp_path / 'obsidian-driver'
    shutil.copytree(EXAMPLE_CONFIG.parents[1], dest)
    return dest / '.syntagmax' / 'config.toml'


def _types(result) -> dict[str, dict]:
    return {t['atype']: t for t in result['artifact_types']}


# --- Session.metamodel() ---


def test_metamodel_is_json_serializable():
    result = _session().metamodel()
    assert json.loads(json.dumps(result)) == result
    assert result['schema_version'] == 1


def test_metamodel_matches_project_syntagmax():
    result = _types(_session().metamodel())
    source = load_metamodel(EXAMPLE_DSL, [])

    # Every declared type, plus the TASK type injected because tasks_enabled = true.
    assert set(result) == set(source['artifacts']) | {'TASK'}
    assert [a for a in result if a != 'TASK'] == list(source['artifacts'])

    for atype, atype_def in source['artifacts'].items():
        attrs = result[atype]['attributes']
        assert [a['name'] for a in attrs] == list(atype_def['attributes'])
        for attr in attrs:
            rules = atype_def['attributes'][attr['name']]
            assert attr['type'] == rules[0]['type_info']['type']
            assert attr['mandatory'] == any(r['presence'] == 'mandatory' for r in rules)
            if attr['type'] == 'enum':
                assert attr['values'] == rules[0]['type_info']['allowed']

    req = {a['name']: a for a in result['REQ']['attributes']}
    assert req['priority']['values'] == ['critical', 'high', 'medium', 'low']
    assert req['justification']['rules'][0]['condition'] == {'anchor': 'derived', 'negated': False}
    assert req['parent']['to_parent'] is True
    assert req['id']['builtin'] is True and req['contents']['builtin'] is True
    assert result['REQ']['parents'] == [
        {'atype': 'SYS', 'relation': 'trace', 'mandatory': True, 'mode': 'timestamp', 'condition': {'anchor': 'derived', 'negated': True}}
    ]
    assert [p['atype'] for p in result['TEST']['parents']] == ['REQ', 'SRC']

    task_status = {a['name']: a for a in result['TASK']['attributes']}['status']
    assert task_status['values'] == ['open', 'closed']


def test_metamodel_markers():
    result = _types(_session().metamodel())
    assert result['SYS']['marker'] == 'SYS'
    assert result['REQ']['marker'] == 'REQ'
    # SRC/TEST come from text records, TASK from no record at all.
    assert result['SRC']['marker'] is None
    assert result['TASK']['marker'] is None


def test_metamodel_does_not_load_artifacts():
    session = _session()
    session.metamodel()
    assert session._cache is None


def test_metamodel_returns_fresh_dict():
    session = _session()
    first = session.metamodel()
    snapshot = copy.deepcopy(first)
    first['artifact_types'][0]['attributes'].clear()
    first['schema_version'] = 99
    assert session.metamodel() == snapshot


def test_metamodel_without_metamodel_file(tmp_path):
    config_path = _copy_project(tmp_path)
    text = config_path.read_text(encoding='utf-8')
    text = re.sub(r'\[metamodel\]\s*\nfilename\s*=\s*"[^"]*"\s*\n', '', text)
    assert '[metamodel]' not in text
    config_path.write_text(text, encoding='utf-8')

    assert _session(config_path).metamodel() == {'schema_version': 1, 'artifact_types': []}


# --- ArtifactView.location ---


def test_location_for_multi_artifact_file(tmp_path):
    config_path = _copy_project(tmp_path)
    (config_path.parents[1] / 'REQ' / 'multi.md').write_text(MULTI, encoding='utf-8')
    session = _session(config_path)

    by_query = {v.aid: v for v in session.query(atype='REQ')}
    for aid, (start, end) in MULTI_EXPECTED.items():
        expected = {'file': 'REQ/multi.md', 'start_line': start, 'end_line': end}
        assert session.get(aid).location == expected, aid
        assert by_query[aid].location == expected, aid
        hits = [v for v in session.search(aid) if v.aid == aid]
        assert hits and hits[0].location == expected, aid


def test_location_for_example_req_and_text_driver():
    session = _session()
    req = session.get('REQ-001')
    assert req.location == {'file': 'REQ/REQ-001.md', 'start_line': 9, 'end_line': 24}

    src = session.get('SRC-001')
    internal = session.artifacts()['SRC-001'].location
    assert src.location == {'file': 'src/telemetry.py', 'start_line': internal.loc_lines[0], 'end_line': internal.loc_lines[1]}


def test_location_is_none_for_non_supporting_drivers():
    session = _session()
    # Sidecar artifact (binary file + sidecar metadata).
    assert session.get('SYS-004').location is None
    assert session.capabilities('sidecar') == set()

    simple = _session(SIMPLE_MD_CONFIG)
    views = simple.query()
    assert views and all(v.location is None for v in views)
    assert 'location' not in simple.capabilities('simple-markdown')
    assert 'location' not in simple.capabilities('ipynb')


def test_location_is_none_for_notebook_locations():
    session = _session()
    artifact = session.artifacts()['REQ-001']
    artifact.location = NotebookLocation(loc_file='n.ipynb', loc_lines=(1, 3), loc_cell=2)
    assert session.get('REQ-001').location is None


def test_location_is_none_for_drivers_without_opt_in(monkeypatch):
    class PlainMarkdown(ObsidianExtractor):
        LOCATION_SUPPORT = False

    monkeypatch.setitem(extract.EXTRACTORS, 'obsidian', PlainMarkdown)
    session = _session()
    assert session.get('REQ-001').location is None
    assert 'location' not in session.capabilities('obsidian')
    assert Extractor.LOCATION_SUPPORT is False


def test_artifact_view_constructible_without_location():
    view = api.ArtifactView(aid='X', atype='REQ', fields={}, parents=[], children=[], latest_revision=None)
    assert view.location is None
