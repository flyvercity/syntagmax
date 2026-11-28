# SPDX-License-Identifier: MIT
# Description: Tests for `syntagmax --json analyze`.

import json
from pathlib import Path

from click.testing import CliRunner

from json_helpers import load, make_project, validate
from syntagmax.cli import rms


def _run(project: Path, tmp_path: Path, *args: str, global_args: tuple[str, ...] = ('--json',)):
    return CliRunner().invoke(
        rms,
        [*global_args, '--no-git', '--cwd', str(project), '-f', '.syntagmax/config.toml', 'analyze', *args],
        env={'SYNTAGMAX_HOME': str(tmp_path / '_fake_home')},
    )


def test_errors_exit_1_and_json_report_written(tmp_path: Path):
    project = make_project(tmp_path, ref='NOPE-9')
    result = _run(project, tmp_path)
    assert result.exit_code == 1, result.output
    report = project / '.syntagmax' / 'outputs' / 'report.json'
    doc = load(report)
    validate(doc, 'analyze')
    assert doc['error_count'] == 1
    assert doc['errors'][0]['category'] == 'reference'
    assert doc['errors'][0]['artifact_id'] == 'REQ-1'
    assert not (project / '.syntagmax' / 'outputs' / 'report.md').exists()
    assert '1 error(s) found' in result.stderr


def test_clean_project_exit_0(tmp_path: Path):
    project = make_project(tmp_path, ref=None)
    result = _run(project, tmp_path)
    assert result.exit_code == 0, result.output
    doc = load(project / '.syntagmax' / 'outputs' / 'report.json')
    validate(doc, 'analyze')
    assert doc['errors'] == [] and doc['error_count'] == 0


def test_console_stdout_is_single_json_document(tmp_path: Path):
    project = make_project(tmp_path, ref='NOPE-9')
    result = _run(project, tmp_path, '--output', 'console', global_args=('--json', '--log', 'debug'))
    assert result.exit_code == 1
    doc = json.loads(result.stdout)  # raises if logging or status text leaked into stdout
    validate(doc, 'analyze')
    assert result.stderr  # log output present, on stderr


def test_explicit_output_used_as_given(tmp_path: Path):
    project = make_project(tmp_path, ref=None)
    out = tmp_path / 'custom' / 'r.json'
    result = _run(project, tmp_path, '--output', str(out))
    assert result.exit_code == 0, result.output
    validate(load(out), 'analyze')


def test_russian_text_and_cyrillic_roundtrip(tmp_path: Path):
    project = make_project(tmp_path, ref='NOPE-9', content='Привет')
    result = _run(project, tmp_path, '--output', 'console', global_args=('--json', '--lang', 'ru'))
    doc = json.loads(result.stdout)
    validate(doc, 'analyze')
    assert set(doc) >= {'error_count', 'errors', 'metrics'}  # keys are not localized
    assert any(ord(c) > 127 for c in doc['errors'][0]['message'])  # localized text is emitted as raw UTF-8
    assert '\\u04' not in result.stdout


def test_suppress_tracing_exits_0(tmp_path: Path):
    project = make_project(tmp_path, ref='NOPE-9')
    result = _run(project, tmp_path, '--suppress-tracing')
    assert result.exit_code == 0, result.output


def test_markdown_default_unchanged(tmp_path: Path):
    project = make_project(tmp_path, ref=None)
    result = _run(project, tmp_path, global_args=())
    assert result.exit_code == 0, result.output
    assert (project / '.syntagmax' / 'outputs' / 'report.md').exists()
    assert not (project / '.syntagmax' / 'outputs' / 'report.json').exists()


def test_warnings_as_errors_with_json(tmp_path: Path):
    project = make_project(tmp_path, ref=None)
    result = _run(project, tmp_path, global_args=('--json', '--warnings-as-errors'))
    assert result.exit_code == 0, result.output


def test_impact_step_and_render_tree_validate(tmp_path: Path):
    project = make_project(tmp_path, ref=None)
    result = _run(project, tmp_path, '--output', 'console', 'impact', global_args=('--json', '--render-tree', '--log', 'silent'))
    assert result.exit_code == 0, result.output
    doc = json.loads(result.stdout)
    validate(doc, 'analyze')
    assert isinstance(doc['impact'], dict)
