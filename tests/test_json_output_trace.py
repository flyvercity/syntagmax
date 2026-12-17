# SPDX-License-Identifier: MIT
# Description: Tests for `syntagmax --json trace`.

import csv
import io
import json
from pathlib import Path

from click.testing import CliRunner

from json_helpers import load, make_project, validate
from syntagmax import json_output as jo
from syntagmax.cli import rms
from syntagmax.trace import TraceMatrix, TraceRecord, render_trace_csv


def _matrix(direction: str = 'forward', attributes: list[str] | None = None) -> TraceMatrix:
    attributes = attributes or []
    return TraceMatrix(
        direction=direction,
        child_type='REQ',
        parent_type='SYS',
        attribute_names=attributes,
        records=[
            TraceRecord(1, 'REQ-1', 'SYS-1; SYS-2', {'status': 'Новый'}),
            TraceRecord(2, 'REQ-2', '', {}),
        ],
    )


def test_to_dict_matches_csv_rows():
    matrix = _matrix(attributes=['status'])
    doc = jo.envelope('trace', **matrix.to_dict())
    validate(doc, 'trace')
    rows = list(csv.reader(io.StringIO(render_trace_csv(matrix))))
    assert len(doc['records']) == len(rows) - 1
    assert doc['records'][0] == {'record_number': 1, 'lead_id': 'REQ-1', 'linked_id': 'SYS-1; SYS-2', 'attributes': {'status': 'Новый'}}
    assert doc['records'][1]['attributes'] == {'status': ''}  # missing attribute filled like the CSV does


def test_to_dict_reverse():
    doc = jo.envelope('trace', **_matrix('reverse').to_dict())
    validate(doc, 'trace')
    assert doc['direction'] == 'reverse'


def _run(project: Path, *args: str, global_args: tuple[str, ...] = ('--json',)):
    return CliRunner().invoke(
        rms,
        [*global_args, '--no-git', '--cwd', str(project), 'trace', '-f', '.syntagmax/config.toml', '--child', 'REQ', '--parent', 'REQ', *args],
    )


def test_console_is_single_json_document(tmp_path: Path):
    project = make_project(tmp_path, ref=None)
    result = _run(project, '--output', 'console', global_args=('--json', '--log', 'debug'))
    assert result.exit_code == 0, result.output
    doc = json.loads(result.stdout)
    validate(doc, 'trace')
    csv_result = _run(project, '--output', 'console', global_args=('--log', 'silent'))
    assert len(doc['records']) == len(csv_result.stdout.strip().splitlines()) - 1


def test_default_file_name_is_json(tmp_path: Path):
    project = make_project(tmp_path, ref=None)
    result = _run(project)
    assert result.exit_code == 0, result.output
    files = list((project / '.syntagmax' / 'outputs' / 'trace').glob('trace-req-req-*'))
    assert [f.suffix for f in files] == ['.json']
    validate(load(files[0]), 'trace')


def test_explicit_output_and_delimiter_ignored(tmp_path: Path):
    project = make_project(tmp_path, ref=None)
    out = tmp_path / 'o' / 'm.json'
    result = _run(project, '--output', str(out), '--delimiter', ';')
    assert result.exit_code == 0, result.output
    validate(load(out), 'trace')


def test_csv_default_unchanged(tmp_path: Path):
    project = make_project(tmp_path, ref=None)
    result = _run(project, '--output', 'console', global_args=('--log', 'silent'))
    assert result.stdout.startswith('RecordNumber,ChildID,ParentID')


def test_plugins_take_over_and_note_on_stderr(tmp_path: Path):
    project = make_project(tmp_path, ref=None)
    plugins_dir = project / '.syntagmax' / 'plugins'
    plugins_dir.mkdir()
    marker = project / 'marker.txt'
    (plugins_dir / 'marker-plugin.py').write_text(
        'from pathlib import Path\ndef export_trace(matrix, config, params):\n    Path(params["marker"]).write_text("OK", encoding="utf-8")\n',
        encoding='utf-8',
    )
    cfg = project / '.syntagmax' / 'config.toml'
    cfg.write_text(
        cfg.read_text(encoding='utf-8')
        + f'\n[[plugin]]\nname = "marker-plugin"\nsource = "local"\n[plugin.params]\nmarker = "{marker.as_posix()}"\n[trace]\nplugins = ["marker-plugin"]\n',
        encoding='utf-8',
    )
    result = _run(project, '--output', 'console')
    assert result.exit_code == 0, result.output
    assert marker.read_text(encoding='utf-8') == 'OK'
    assert result.stdout.strip() == ''
    assert '--json does not apply to trace plugins' in result.stderr
