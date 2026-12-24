# SPDX-License-Identifier: MIT
# Description: Comprehensive tests for Syntagmax exit codes and CLI error classes.

from pathlib import Path
from unittest.mock import patch

import git
import pytest
from click.testing import CliRunner

from syntagmax.cli import rms
from syntagmax.errors import (
    ConfigurationError,
    DataInputError,
    ExitCode,
    ExternalToolError,
    FatalError,
    FileSystemError,
    GitError,
    InternalError,
    InterruptedExecutionError,
    InvalidArtifactIdentifier,
    PluginError,
    RMSException,
    UnsupportedOperation,
    UsageFailureError,
    ValidationFailureError,
    WarningsPromotedError,
)


def _isolated_env(tmp_path: Path) -> dict[str, str]:
    return {
        'SYNTAGMAX_HOME': str(tmp_path / '_fake_home'),
        'GIT_AUTHOR_NAME': 'Test',
        'GIT_AUTHOR_EMAIL': 'test@example.com',
        'GIT_COMMITTER_NAME': 'Test',
        'GIT_COMMITTER_EMAIL': 'test@example.com',
    }


def _invoke(tmp_path: Path, *args: str):
    return CliRunner().invoke(rms, list(args), env=_isolated_env(tmp_path))


def _make_obsidian_project(
    tmp_path: Path,
    *,
    req_body: str = '[REQ]\nValid requirement.\n[id] REQ-001\n',
    metamodel: str = 'artifact REQ:\n    id is string as REQ-{num:3}\n    attribute contents is mandatory string\n',
    config_extra: str = '',
    markers: str = '',
) -> Path:
    sx = tmp_path / '.syntagmax'
    sx.mkdir(parents=True, exist_ok=True)
    markers_line = f'markers = {markers}\n' if markers else ''
    (sx / 'config.toml').write_text(
        f'base = ".."\n{config_extra}\n'
        f'[[input]]\nname = "reqs"\ndir = "reqs"\ndriver = "obsidian"\natype = "REQ"\n{markers_line}\n'
        f'[metamodel]\nfilename = "project.syntagmax"\n',
        encoding='utf-8',
    )
    (sx / 'project.syntagmax').write_text(metamodel, encoding='utf-8')
    reqs = tmp_path / 'reqs'
    reqs.mkdir(exist_ok=True)
    (reqs / 'reqs.md').write_text(req_body, encoding='utf-8')
    return tmp_path


class TestExitCodeTaxonomyAndHierarchy:
    """Every non-successful exit class has a distinct numerical ExitCode."""

    def test_all_exit_codes_are_distinct(self):
        values = [int(c) for c in ExitCode]
        assert len(values) == len(set(values))
        assert ExitCode.OK == 0
        assert ExitCode.VALIDATION_ERROR == 1
        assert ExitCode.USAGE_ERROR == 2
        assert ExitCode.DATA_ERROR == 65
        assert ExitCode.GIT_ERROR == 66
        assert ExitCode.EXTERNAL_TOOL_ERROR == 69
        assert ExitCode.INTERNAL_ERROR == 70
        assert ExitCode.IO_ERROR == 74
        assert ExitCode.PLUGIN_ERROR == 76
        assert ExitCode.WARNINGS_ERROR == 77
        assert ExitCode.CONFIG_ERROR == 78
        assert ExitCode.INTERRUPTED == 130

    def test_typed_exceptions_preserve_fatal_error_compatibility(self):
        cases = [
            (ValidationFailureError('v'), ExitCode.VALIDATION_ERROR),
            (UsageFailureError('u'), ExitCode.USAGE_ERROR),
            (DataInputError('d'), ExitCode.DATA_ERROR),
            (GitError('g'), ExitCode.GIT_ERROR),
            (ExternalToolError('x'), ExitCode.EXTERNAL_TOOL_ERROR),
            (InternalError('i'), ExitCode.INTERNAL_ERROR),
            (FileSystemError('fs'), ExitCode.IO_ERROR),
            (PluginError('p'), ExitCode.PLUGIN_ERROR),
            (WarningsPromotedError('w'), ExitCode.WARNINGS_ERROR),
            (ConfigurationError('c'), ExitCode.CONFIG_ERROR),
        ]
        for err, expected_code in cases:
            assert isinstance(err, FatalError)
            assert isinstance(err, RMSException)
            assert err.exit_code == int(expected_code)

        assert InvalidArtifactIdentifier('bad').exit_code == int(ExitCode.VALIDATION_ERROR)
        assert UnsupportedOperation('no').exit_code == int(ExitCode.CONFIG_ERROR)
        assert InterruptedExecutionError('int').exit_code == int(ExitCode.INTERRUPTED)


class TestUsageErrorsExit2:
    """All CLI option/syntax/combination errors exit with USAGE_ERROR (2)."""

    @pytest.mark.parametrize(
        'args',
        [
            ('--unknown-global-flag', 'analyze'),
            ('publish',),
            ('--json', 'publish', '--all'),
            ('publish', '--all', '--single', '--date-suffix'),
            ('edit', 'identification'),
            ('edit', 'identification', '--all', '--atype', 'REQ'),
            ('edit', 'attrs', '-s', 'reqs', '-o', 'del'),
            ('edit', 'attrs', '-s', 'reqs', '-o', 'replace', '-n', 'status'),
            ('edit', 'attrs', '-s', 'reqs', '-o', 'add', '-l', 'val'),
            ('edit', 'markers', 'renumber'),
            ('edit', 'markers', 'renumber', '--all', '--section', 'reqs'),
            ('ai', 'verify', 'task.md', '--agent', 'kiro', '--command', 'echo {prompt}'),
            ('ai', 'verify', 'task.md', '--command', 'echo without_placeholder'),
            ('trace', '--child', 'REQ'),
        ],
    )
    def test_usage_error_combinations(self, tmp_path: Path, args: tuple[str, ...]):
        result = _invoke(tmp_path, '--cwd', str(tmp_path), *args)
        assert result.exit_code == ExitCode.USAGE_ERROR, f'Args {args} gave {result.exit_code}: {result.output}'


class TestConfigErrorsExit78:
    """Missing/malformed configuration, metamodel, publish config, or section exits with CONFIG_ERROR (78)."""

    def test_missing_config_across_commands(self, tmp_path: Path):
        commands = [
            ('analyze',),
            ('publish', '--all'),
            ('trace', '--child', 'REQ', '--parent', 'REQ'),
            ('change', 'report', '--base', 'HEAD', '--target', 'HEAD'),
            ('change', 'baseline', 'v1.0.0'),
            ('edit', 'identification', '--all'),
            ('edit', 'attrs', '-s', 'reqs', '-n', 'status'),
            ('edit', 'markers', 'renumber', '--all'),
            ('mcp', 'run'),
            ('ai', 'verify', 'task.md'),
        ]
        for cmd in commands:
            result = _invoke(tmp_path, '--cwd', str(tmp_path), *cmd)
            assert result.exit_code == ExitCode.CONFIG_ERROR, f'Command {cmd} gave {result.exit_code}: {result.output}'

    def test_pydantic_schema_validation_error_in_config_toml(self, tmp_path: Path):
        sx = tmp_path / '.syntagmax'
        sx.mkdir()
        (sx / 'config.toml').write_text('log_level = "not-a-level"\n', encoding='utf-8')
        result = _invoke(tmp_path, '--cwd', str(tmp_path), 'analyze')
        assert result.exit_code == ExitCode.CONFIG_ERROR
        assert 'Invalid configuration' in result.output
        assert 'Traceback' not in result.output

    def test_invalid_metamodel_exits_78_and_prints_all_errors(self, tmp_path: Path):
        _make_obsidian_project(
            tmp_path,
            metamodel='artifact REQ:\n    attribute title is optional string\n',
        )
        result = _invoke(tmp_path, '--no-git', '--cwd', str(tmp_path), 'analyze')
        assert result.exit_code == ExitCode.CONFIG_ERROR
        flat = ' '.join(result.output.split())
        assert 'missing an id attribute' in flat
        assert 'missing a contents attribute' in flat

    def test_unknown_driver_exits_78(self, tmp_path: Path):
        sx = tmp_path / '.syntagmax'
        sx.mkdir()
        (sx / 'config.toml').write_text(
            'base = ".."\n[[input]]\nname = "reqs"\ndir = "reqs"\ndriver = "nonexistent-driver"\n',
            encoding='utf-8',
        )
        (tmp_path / 'reqs').mkdir()
        result = _invoke(tmp_path, '--no-git', '--cwd', str(tmp_path), 'analyze', 'extract')
        assert result.exit_code == ExitCode.CONFIG_ERROR
        assert 'Unknown driver "nonexistent-driver"' in result.output

    def test_edit_markers_unknown_section_exits_78(self, tmp_path: Path):
        _make_obsidian_project(tmp_path, markers='["COM"]')
        result = _invoke(tmp_path, '--no-git', '--cwd', str(tmp_path), 'edit', 'markers', 'renumber', '--section', 'missing')
        assert result.exit_code == ExitCode.CONFIG_ERROR
        assert 'Section "missing" not found' in result.output

    def test_ai_unknown_agent_exits_78(self, tmp_path: Path):
        _make_obsidian_project(tmp_path)
        task_file = tmp_path / 'TASK-IMPACT-REQ-001-SYS-001.md'
        task_file.write_text(
            '---\nid: TASK-IMPACT-REQ-001-SYS-001\nstatus: open\nparent_revision: abc1234\n---\n\n'
            '## Parent (Updated)\n- **ID:** SYS-001\n- **Type:** SYS\n- **File:** sys.md\n\n'
            '## Child (Outdated)\n- **ID:** REQ-001\n- **Type:** REQ\n- **File:** reqs/reqs.md\n',
            encoding='utf-8',
        )
        result = _invoke(tmp_path, '--cwd', str(tmp_path), 'ai', 'verify', str(task_file), '--agent', 'no-such-agent')
        assert result.exit_code == ExitCode.CONFIG_ERROR
        assert "Unknown agent 'no-such-agent'" in result.output


class TestValidationErrorsExit1:
    """Domain/artifact/extraction errors exit with VALIDATION_ERROR (1) across commands."""

    def test_publish_duplicate_block_ids_writes_output_and_exits_1(self, tmp_path: Path):
        _make_obsidian_project(
            tmp_path,
            req_body='[COM 1]first[/COM]\n\n[COM 1]duplicate[/COM]\n\n[REQ]\nBody\n[id] REQ-001\n',
            markers='["COM"]',
        )
        out_file = tmp_path / 'published.md'
        result = _invoke(tmp_path, '--no-git', '--cwd', str(tmp_path), 'publish', '--all', '--single', '--output', str(out_file))
        assert result.exit_code == ExitCode.VALIDATION_ERROR, result.output
        assert out_file.is_file()
        assert 'Duplicate block ID "1"' in result.output

    def test_publish_extraction_error_block_writes_output_and_exits_1(self, tmp_path: Path):
        # NBSP inside inline [id] tag produces an ErrorBlock during extraction
        _make_obsidian_project(
            tmp_path,
            req_body='[REQ]\nBody\n[id]\xa0REQ-001\n',
        )
        out_file = tmp_path / 'published.md'
        result = _invoke(tmp_path, '--no-git', '--cwd', str(tmp_path), 'publish', '--all', '--single', '--output', str(out_file))
        assert result.exit_code == ExitCode.VALIDATION_ERROR, result.output
        assert out_file.is_file()
        assert 'Publish error' in out_file.read_text(encoding='utf-8')

    def test_trace_with_extraction_errors_writes_output_and_exits_1(self, tmp_path: Path):
        _make_obsidian_project(
            tmp_path,
            req_body='[REQ]\nValid.\n[id] REQ-001\n\n[REQ]\nDuplicate ID.\n[id] REQ-001\n',
        )
        out_csv = tmp_path / 'trace.csv'
        result = _invoke(
            tmp_path, '--no-git', '--cwd', str(tmp_path), 'trace', '--child', 'REQ', '--parent', 'REQ', '--output', str(out_csv)
        )
        assert result.exit_code == ExitCode.VALIDATION_ERROR, result.output
        assert out_csv.is_file()
        assert 'REQ-001' in out_csv.read_text(encoding='utf-8')

    def test_trace_json_with_extraction_errors_writes_json_and_exits_1(self, tmp_path: Path):
        _make_obsidian_project(
            tmp_path,
            req_body='[REQ]\nValid.\n[id] REQ-001\n\n[REQ]\nDuplicate ID.\n[id] REQ-001\n',
        )
        result = _invoke(
            tmp_path, '--json', '--no-git', '--cwd', str(tmp_path), 'trace', '--child', 'REQ', '--parent', 'REQ', '--output', 'console'
        )
        assert result.exit_code == ExitCode.VALIDATION_ERROR
        assert '"command": "trace"' in result.stdout

    def test_edit_attrs_with_extraction_errors_edits_valid_and_exits_1(self, tmp_path: Path):
        _make_obsidian_project(
            tmp_path,
            req_body='[REQ]\nValid.\n[id] REQ-001\n\n[REQ]\nBad\n[id]\xa0REQ-002\n',
            metamodel='artifact REQ:\n    id is string\n    attribute contents is mandatory string\n    attribute status is optional string\n',
        )
        result = _invoke(tmp_path, '--no-git', '--cwd', str(tmp_path), 'edit', 'attrs', '-s', 'reqs', '-n', 'status', '-l', 'draft')
        assert result.exit_code == ExitCode.VALIDATION_ERROR, result.output
        updated = (tmp_path / 'reqs' / 'reqs.md').read_text(encoding='utf-8')
        assert 'status: draft' in updated

    def test_edit_identification_with_extraction_errors_exits_1(self, tmp_path: Path):
        _make_obsidian_project(
            tmp_path,
            req_body='[REQ]\nBad\n[id]\xa0REQ-001\n',
        )
        result = _invoke(tmp_path, '--no-git', '--cwd', str(tmp_path), 'edit', 'identification', '--all')
        assert result.exit_code == ExitCode.VALIDATION_ERROR

    def test_mcp_run_with_validation_errors_exits_1(self, tmp_path: Path):
        _make_obsidian_project(
            tmp_path,
            req_body='[REQ]\nBad ID for schema REQ-{num:3}.\n[id] WRONG\n',
        )
        result = _invoke(tmp_path, '--no-git', '--cwd', str(tmp_path), 'mcp', 'run')
        assert result.exit_code == ExitCode.VALIDATION_ERROR


class TestDataInputErrorsExit65:
    """Malformed runtime input files or directory preconditions exit with DATA_ERROR (65)."""

    def test_init_example_non_empty_directory_exits_65(self, tmp_path: Path):
        (tmp_path / 'existing.txt').write_text('hello', encoding='utf-8')
        result = _invoke(tmp_path, '--cwd', str(tmp_path), 'init', '--example')
        assert result.exit_code == ExitCode.DATA_ERROR
        assert 'not empty' in result.output

    def test_edit_attrs_missing_csv_exits_65(self, tmp_path: Path):
        _make_obsidian_project(tmp_path)
        result = _invoke(
            tmp_path, '--no-git', '--cwd', str(tmp_path), 'edit', 'attrs', '-s', 'reqs', '-n', 'status', '--csv', 'missing.csv'
        )
        assert result.exit_code == ExitCode.DATA_ERROR
        assert 'CSV file not found' in result.output

    def test_ai_verify_missing_or_invalid_task_file_exits_65(self, tmp_path: Path):
        _make_obsidian_project(tmp_path)
        missing_res = _invoke(tmp_path, '--cwd', str(tmp_path), 'ai', 'verify', 'nonexistent_task.md')
        assert missing_res.exit_code == ExitCode.DATA_ERROR
        assert 'Task file not found' in missing_res.output

        bad_task = tmp_path / 'bad_task.md'
        bad_task.write_text('no frontmatter here\n', encoding='utf-8')
        bad_res = _invoke(tmp_path, '--cwd', str(tmp_path), 'ai', 'verify', str(bad_task))
        assert bad_res.exit_code == ExitCode.DATA_ERROR
        assert 'no valid frontmatter' in bad_res.output


class TestGitErrorsExit66:
    """Git precondition, revision, and baseline failures exit with GIT_ERROR (66)."""

    def test_change_report_not_a_git_repo_exits_66(self, tmp_path: Path):
        _make_obsidian_project(tmp_path)
        result = _invoke(tmp_path, '--cwd', str(tmp_path), 'change', 'report', '--base', 'HEAD', '--target', 'HEAD')
        assert result.exit_code == ExitCode.GIT_ERROR
        assert 'Not a git repository' in result.output

    def test_change_report_unknown_revision_exits_66(self, tmp_path: Path):
        _make_obsidian_project(tmp_path)
        (tmp_path / '.gitignore').write_text('.syntagmax/worktrees/\n', encoding='utf-8')
        repo = git.Repo.init(tmp_path)
        repo.git.add(A=True)
        repo.index.commit('init', author=git.Actor('Test', 'test@example.com'), committer=git.Actor('Test', 'test@example.com'))

        result = _invoke(tmp_path, '--cwd', str(tmp_path), 'change', 'report', '--base', 'does-not-exist', '--target', 'HEAD')
        assert result.exit_code == ExitCode.GIT_ERROR
        assert 'Cannot resolve revision' in result.output


class TestExternalToolErrorsExit69:
    """External tool/agent failures exit with EXTERNAL_TOOL_ERROR (69)."""

    def test_ai_verify_agent_nonzero_exit_exits_69(self, tmp_path: Path):
        _make_obsidian_project(tmp_path)
        task_file = tmp_path / 'TASK-IMPACT-REQ-001-SYS-001.md'
        task_file.write_text(
            '---\nid: TASK-IMPACT-REQ-001-SYS-001\nstatus: open\nparent_revision: abc1234\n---\n\n'
            '## Parent (Updated)\n- **ID:** SYS-001\n- **Type:** SYS\n- **File:** reqs/reqs.md\n\n'
            '## Child (Outdated)\n- **ID:** REQ-001\n- **Type:** REQ\n- **File:** reqs/reqs.md\n',
            encoding='utf-8',
        )
        with patch('syntagmax.cli_ai.invoke_agent', return_value=42):
            result = _invoke(tmp_path, '--cwd', str(tmp_path), 'ai', 'verify', str(task_file), '--command', 'echo {prompt}')
        assert result.exit_code == ExitCode.EXTERNAL_TOOL_ERROR
        assert 'Agent exited with code 42' in result.output


class TestPluginErrorsExit76:
    """Plugin load or hook contract failures exit with PLUGIN_ERROR (76)."""

    def test_missing_local_plugin_exits_76(self, tmp_path: Path):
        _make_obsidian_project(
            tmp_path,
            config_extra='[[plugin]]\nname = "missing-plugin"\nsource = "local"\n',
        )
        result = _invoke(tmp_path, '--no-git', '--cwd', str(tmp_path), 'publish', '--all', '--single')
        assert result.exit_code == ExitCode.PLUGIN_ERROR
        assert 'local plugin not found' in result.output

    def test_plugin_hook_exception_exits_76(self, tmp_path: Path):
        _make_obsidian_project(
            tmp_path,
            config_extra='[[plugin]]\nname = "boom"\nsource = "local"\n',
        )
        plugins_dir = tmp_path / '.syntagmax' / 'plugins'
        plugins_dir.mkdir()
        (plugins_dir / 'boom.py').write_text(
            'def transform_markdown(md, config, params):\n    raise RuntimeError("kaboom")\n',
            encoding='utf-8',
        )
        result = _invoke(tmp_path, '--no-git', '--cwd', str(tmp_path), 'publish', '--all', '--single')
        assert result.exit_code == ExitCode.PLUGIN_ERROR
        assert 'kaboom' in result.output


class TestWarningsIoInternalAndInterruptExitCodes:
    """Verify WARNINGS_ERROR (77), IO_ERROR (74), INTERNAL_ERROR (70), and INTERRUPTED (130)."""

    def test_warnings_as_errors_exits_77_when_otherwise_clean(self, tmp_path: Path):
        # Project without metamodel emits "No static validation model" warning and has 0 validation errors
        sx = tmp_path / '.syntagmax'
        sx.mkdir()
        (sx / 'config.toml').write_text(
            'base = ".."\n[[input]]\nname = "reqs"\ndir = "reqs"\ndriver = "obsidian"\n',
            encoding='utf-8',
        )
        reqs = tmp_path / 'reqs'
        reqs.mkdir()
        (reqs / 'a.md').write_text('[REQ]\nHello\n[id] REQ-001\n', encoding='utf-8')

        result = _invoke(tmp_path, '--warnings-as-errors', '--no-git', '--cwd', str(tmp_path), 'analyze', 'extract')
        assert result.exit_code == ExitCode.WARNINGS_ERROR

    def test_io_error_exits_74(self, tmp_path: Path):
        _make_obsidian_project(tmp_path)
        with patch('syntagmax.cli.process', side_effect=PermissionError('access denied')):
            result = _invoke(tmp_path, '--no-git', '--cwd', str(tmp_path), 'analyze')
        assert result.exit_code == ExitCode.IO_ERROR
        assert 'I/O error' in result.output

    def test_unexpected_exception_exits_70(self, tmp_path: Path):
        _make_obsidian_project(tmp_path)
        with patch('syntagmax.cli.process', side_effect=ZeroDivisionError('unexpected bug')):
            result = _invoke(tmp_path, '--no-git', '--cwd', str(tmp_path), 'analyze')
        assert result.exit_code == ExitCode.INTERNAL_ERROR
        assert 'Internal error' in result.output

    def test_init_example_missing_packaged_resource_exits_70(self, tmp_path: Path):
        with patch('syntagmax.init_cmd.get_example_root', return_value=None):
            result = _invoke(tmp_path, '--cwd', str(tmp_path), 'init', '--example')
        assert result.exit_code == ExitCode.INTERNAL_ERROR

    def test_keyboard_interrupt_exits_130(self, tmp_path: Path):
        _make_obsidian_project(tmp_path)
        with patch('syntagmax.cli.process', side_effect=KeyboardInterrupt()):
            result = _invoke(tmp_path, '--no-git', '--cwd', str(tmp_path), 'analyze')
        assert result.exit_code == ExitCode.INTERRUPTED
        assert 'Interrupted' in result.output

    def test_json_mode_routes_fatal_errors_to_stderr_only(self, tmp_path: Path):
        result = _invoke(tmp_path, '--json', '--cwd', str(tmp_path), 'analyze')
        assert result.exit_code == ExitCode.CONFIG_ERROR
        assert result.stdout == ''
        assert 'Configuration file' in result.stderr
