# SPDX-License-Identifier: MIT
# Description: CLI-level tests for the exit code of `syntagmax analyze`.

import logging
from pathlib import Path

from click.testing import CliRunner

from syntagmax.cli import rms
from syntagmax.errors import ExitCode
from syntagmax.log_utils import WarningsAsErrorsHandler, get_warnings_handler


def _make_project(tmp_path: Path, ref: str | None) -> Path:
    """Create a small project. `ref` is the value of the optional reference attribute (None = no reference)."""
    syntagmax_dir = tmp_path / '.syntagmax'
    syntagmax_dir.mkdir()
    (syntagmax_dir / 'config.toml').write_text(
        'base = ".."\n\n[[input]]\nname = "reqs"\ndir = "reqs"\ndriver = "obsidian"\n\n[metamodel]\nfilename = "project.syntagmax"\n',
        encoding='utf-8',
    )
    (syntagmax_dir / 'project.syntagmax').write_text(
        'artifact REQ:\n    id is string\n    attribute contents is mandatory string\n    attribute ref is optional reference\n',
        encoding='utf-8',
    )
    reqs = tmp_path / 'reqs'
    reqs.mkdir()
    body = '[REQ]\nHello\n[id] REQ-1\n'
    if ref is not None:
        body += f'```yaml\nattrs:\n  ref: {ref}\n```\n'
    (reqs / 'a.md').write_text(body, encoding='utf-8')
    return tmp_path


def _run(project: Path, tmp_path: Path, *args: str, global_args: tuple[str, ...] = ()):
    runner = CliRunner()
    return runner.invoke(
        rms,
        [*global_args, '--no-git', '--cwd', str(project), '-f', '.syntagmax/config.toml', 'analyze', *args],
        env={'SYNTAGMAX_HOME': str(tmp_path / '_fake_home')},
    )


def test_errors_exit_1_and_report_written(tmp_path: Path):
    project = _make_project(tmp_path, ref='NOPE-9')
    result = _run(project, tmp_path)
    assert result.exit_code == 1, result.output
    assert '1 error(s) found' in result.output
    assert (project / '.syntagmax' / 'outputs' / 'report.md').exists()


def test_no_errors_exit_0(tmp_path: Path):
    project = _make_project(tmp_path, ref=None)
    result = _run(project, tmp_path)
    assert result.exit_code == 0, result.output


def test_suppressed_tracing_errors_exit_0(tmp_path: Path):
    project = _make_project(tmp_path, ref='NOPE-9')
    result = _run(project, tmp_path, '--suppress-tracing')
    assert result.exit_code == 0, result.output


def test_warning_only_exit_0_and_warnings_as_errors_exit_77(tmp_path: Path):
    # Suppressed tracing errors are logged as warnings: no report errors, only warnings.
    project = _make_project(tmp_path, ref='NOPE-9')
    assert _run(project, tmp_path, '--suppress-tracing').exit_code == 0
    result = _run(project, tmp_path, '--suppress-tracing', global_args=('--warnings-as-errors',))
    assert result.exit_code == ExitCode.WARNINGS_ERROR, result.output


def test_console_output_with_errors_exit_1(tmp_path: Path):
    project = _make_project(tmp_path, ref='NOPE-9')
    result = _run(project, tmp_path, '--output', 'console')
    assert result.exit_code == 1, result.output
    assert 'NOPE-9' in result.output
    assert 'Report written to' not in result.output


def test_non_default_step_with_errors_exit_1(tmp_path: Path):
    project = _make_project(tmp_path, ref='NOPE-9')
    result = _run(project, tmp_path, 'tree')
    assert result.exit_code == 1, result.output


def test_errors_and_warnings_as_errors_exit_1(tmp_path: Path):
    project = _make_project(tmp_path, ref='NOPE-9')
    result = _run(project, tmp_path, global_args=('--warnings-as-errors',))
    assert result.exit_code == 1, result.output
    assert (project / '.syntagmax' / 'outputs' / 'report.md').exists()


def test_cleanup_runs_after_error_exit(tmp_path: Path):
    (tmp_path / 'bad').mkdir()
    bad = _make_project(tmp_path / 'bad', ref='NOPE-9')
    result = _run(bad, tmp_path, global_args=('--warnings-as-errors',))
    assert result.exit_code == 1, result.output
    assert not any(isinstance(h, WarningsAsErrorsHandler) for h in logging.getLogger().handlers)
    assert get_warnings_handler() is None

    (tmp_path / 'good').mkdir()
    good = _make_project(tmp_path / 'good', ref=None)
    result = _run(good, tmp_path)
    assert result.exit_code == 0, result.output
