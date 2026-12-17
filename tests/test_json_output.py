# SPDX-License-Identifier: MIT
# Description: Tests for the global --json flag plumbing and the json_output helpers.

import json
import logging
from datetime import date, datetime
from enum import Enum
from pathlib import Path

import click
from benedict import benedict
from click.testing import CliRunner

import syntagmax.utils as u
from syntagmax import json_output as jo
from syntagmax.cli import rms


class Color(Enum):
    RED = 'red'


def test_to_jsonable_normalizes_types():
    doc = {
        'b': benedict({'x': 1}),
        'e': Color.RED,
        'p': Path('a/b'),
        'd': date(2026, 1, 2),
        'dt': datetime(2026, 1, 2, 3, 4, 5),
        't': (1, 2),
        'n': None,
    }
    out = jo.to_jsonable(doc)
    assert out == {'b': {'x': 1}, 'e': 'red', 'p': 'a/b', 'd': '2026-01-02', 'dt': '2026-01-02T03:04:05', 't': [1, 2], 'n': None}
    json.dumps(out)


def test_envelope_and_dumps_keep_unicode():
    text = jo.dumps(jo.envelope('analyze', message='Привет'))
    assert 'Привет' in text and text.endswith('\n')
    doc = json.loads(text)
    assert doc['schema_version'] == 1 and doc['command'] == 'analyze'


def test_json_name():
    assert jo.json_name('out/report.md') == str(Path('out/report.json'))
    assert jo.json_name('x.csv') == 'x.json'
    assert jo.json_name('plain') == 'plain.json'


def test_emit_file_creates_parents(tmp_path: Path):
    target = tmp_path / 'a' / 'b' / 'r.json'
    jo.emit({'k': 'v'}, str(target))
    assert json.loads(target.read_text(encoding='utf-8')) == {'k': 'v'}


def test_emit_console(capsys):
    jo.emit({'k': 1}, 'console')
    assert json.loads(capsys.readouterr().out) == {'k': 1}


def test_is_json():
    assert jo.is_json({'json_output': True}) is True
    assert jo.is_json({}) is False
    assert jo.is_json(None) is False


def _probe_group():
    """A tiny command attached to rms that prints via pprint and logging."""

    @click.command('probe-json-flag')
    def probe():
        u.pprint('pprint-message')
        logging.getLogger('probe').warning('log-message')
        click.echo('stdout-payload')

    return probe


def test_json_flag_routes_status_to_stderr(tmp_path: Path):
    rms.add_command(_probe_group())
    try:
        runner = CliRunner()
        result = runner.invoke(rms, ['--json', '--cwd', str(tmp_path), 'probe-json-flag'])
        assert result.exit_code == 0, result.output
        assert result.stdout.strip() == 'stdout-payload'
        assert 'pprint-message' in result.stderr
        assert 'log-message' in result.stderr
        assert 'log-message' not in result.stdout

        # No state leak: a plain run in the same process prints to stdout again.
        result = runner.invoke(rms, ['--cwd', str(tmp_path), 'probe-json-flag'])
        assert result.exit_code == 0, result.output
        assert 'pprint-message' in result.stdout
        assert 'pprint-message' not in result.stderr
    finally:
        rms.commands.pop('probe-json-flag', None)
        u.use_stderr(False)


def test_help_lists_json_flag():
    result = CliRunner().invoke(rms, ['--help'])
    assert '--json' in result.output
