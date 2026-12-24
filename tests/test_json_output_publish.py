# SPDX-License-Identifier: MIT
# Description: `--json` rejection for publish and no-op for non-report commands.

import json
from pathlib import Path

from click.testing import CliRunner

from json_helpers import make_project
from syntagmax.cli import rms
from syntagmax.errors import ExitCode


def test_publish_json_rejected_before_config_loading(tmp_path: Path):
    # No project at all: the --json usage error must win over the missing-config error.
    result = CliRunner().invoke(rms, ['--json', '--cwd', str(tmp_path), 'publish', '--all'])
    assert result.exit_code == ExitCode.USAGE_ERROR
    assert '--json' in result.output


def test_publish_json_rejected_in_valid_project(tmp_path: Path):
    project = make_project(tmp_path, ref=None)
    out = project / 'pub'
    result = CliRunner().invoke(
        rms, ['--json', '--no-git', '--cwd', str(project), '-f', '.syntagmax/config.toml', 'publish', '--all', '--output', str(out)]
    )
    assert result.exit_code == ExitCode.USAGE_ERROR
    assert '--json' in result.output
    assert not out.exists()


def test_publish_without_json_still_works_input_validation(tmp_path: Path):
    result = CliRunner().invoke(rms, ['--cwd', str(tmp_path), 'publish'])
    assert result.exit_code == ExitCode.USAGE_ERROR


def test_json_ignored_by_init(tmp_path: Path):
    result = CliRunner().invoke(rms, ['--json', '--cwd', str(tmp_path), 'init'])
    assert result.exit_code == 0, result.output
    assert (tmp_path / '.syntagmax').exists()


def test_json_ignored_by_schema_config(tmp_path: Path):
    result = CliRunner().invoke(rms, ['--json', 'schema', 'config'])
    assert result.exit_code == 0, result.output
    assert 'properties' in json.loads(result.stdout)
