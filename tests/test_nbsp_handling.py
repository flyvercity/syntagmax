# SPDX-License-Identifier: MIT
"""NBSP handling: attributes are errors, contents are warnings (obsidian and simple-markdown drivers)."""

import logging
from pathlib import Path

import pytest
from click.testing import CliRunner

from syntagmax.blocks import ArtifactBlock, ErrorBlock
from syntagmax.cli import rms
from syntagmax.config import Config, InputRecord
from syntagmax.extractors.obsidian import ObsidianExtractor
from syntagmax.extractors.simple_markdown import SimpleMarkdownExtractor
from syntagmax.i18n import setup_i18n
from syntagmax.params import Params

NB = '\xa0'
WARN_FRAGMENT = 'detected in contents of requirement'


@pytest.fixture(autouse=True)
def reset_i18n():
    yield
    setup_i18n('en')


@pytest.fixture
def params():
    return Params(
        verbose=False,
        render_tree=False,
        ai=False,
        cwd='.',
        no_git=True,
        allow_dirty_worktree=True,
        suppress_tracing=True,
    )


def _extractor(params, tmp_path, driver):
    cfg = tmp_path / 'config.toml'
    cfg.write_text(f'base = "."\n[[input]]\nname = "t"\ndir = "."\ndriver = "{driver}"\natype = "REQ"\n', encoding='utf-8')
    config = Config(params=params, config_filename=cfg)
    record = InputRecord(
        name='t', dir='.', record_base=tmp_path, filepaths=[], driver=driver, default_atype='REQ', marker='REQ'
    )
    cls = ObsidianExtractor if driver == 'obsidian' else SimpleMarkdownExtractor
    return cls(config, record)


def _obsidian(contents='Plain text.', field_text='Title', yaml_status='draft'):
    return f'[REQ]\n{contents}\n[title] {field_text}\n```yaml\nattrs:\n  id: REQ-001\n  status: {yaml_status}\n```\n'


def _simple(body='Plain body.', title='Title', status_sep=' '):
    return f'---\nid: REQ-001\ntitle: {title}\nstatus:{status_sep}draft\n---\n{body}\n'


class TestObsidianNbsp:
    def _run(self, params, tmp_path, text):
        f = tmp_path / 'a.md'
        f.write_text(text, encoding='utf-8')
        return _extractor(params, tmp_path, 'obsidian').extract_blocks_from_file(f)

    def test_neither(self, params, tmp_path, caplog):
        with caplog.at_level(logging.WARNING):
            blocks = self._run(params, tmp_path, _obsidian())
        assert any(isinstance(b, ArtifactBlock) for b in blocks)
        assert not [r for r in caplog.records if 'NBSP' in r.getMessage()]

    def test_contents_only_is_warning(self, params, tmp_path, caplog):
        with caplog.at_level(logging.WARNING):
            blocks = self._run(params, tmp_path, _obsidian(contents=f'Some{NB}text.'))
        assert any(isinstance(b, ArtifactBlock) for b in blocks)
        assert not any(isinstance(b, ErrorBlock) for b in blocks)
        msgs = [r.getMessage() for r in caplog.records if r.levelno == logging.WARNING and WARN_FRAGMENT in r.getMessage()]
        assert len(msgs) == 1
        assert 'line 1' in msgs[0] and 'a.md' in msgs[0]

    def test_yaml_attr_is_error(self, params, tmp_path):
        blocks = self._run(params, tmp_path, _obsidian(yaml_status=f'dr{NB}aft'))
        assert any(isinstance(b, ErrorBlock) for b in blocks)
        assert not any(isinstance(b, ArtifactBlock) for b in blocks)

    def test_inline_field_is_error(self, params, tmp_path):
        blocks = self._run(params, tmp_path, _obsidian(field_text=f'A{NB}B'))
        assert any(isinstance(b, ErrorBlock) for b in blocks)
        assert not any(isinstance(b, ArtifactBlock) for b in blocks)

    def test_both_is_error(self, params, tmp_path):
        blocks = self._run(params, tmp_path, _obsidian(contents=f'x{NB}y', yaml_status=f'd{NB}raft'))
        assert any(isinstance(b, ErrorBlock) for b in blocks)
        assert not any(isinstance(b, ArtifactBlock) for b in blocks)

    def test_russian_warning(self, params, tmp_path, caplog):
        params['language'] = 'ru'
        with caplog.at_level(logging.WARNING):
            self._run(params, tmp_path, _obsidian(contents=f'Some{NB}text.'))
        assert any('в содержимом требования' in r.getMessage() for r in caplog.records)


class TestSimpleMarkdownNbsp:
    def _run(self, params, tmp_path, text):
        f = tmp_path / 'a.md'
        f.write_text(text, encoding='utf-8')
        return _extractor(params, tmp_path, 'simple-markdown').extract_blocks_from_file(f)

    def test_neither(self, params, tmp_path, caplog):
        with caplog.at_level(logging.WARNING):
            blocks = self._run(params, tmp_path, _simple())
        assert isinstance(blocks[0], ArtifactBlock)
        assert not [r for r in caplog.records if 'NBSP' in r.getMessage()]

    def test_body_only_is_warning_with_line(self, params, tmp_path, caplog):
        text = _simple(body=f'Line one.\nTwo{NB}words.')
        with caplog.at_level(logging.WARNING):
            blocks = self._run(params, tmp_path, text)
        assert isinstance(blocks[0], ArtifactBlock)
        msgs = [r.getMessage() for r in caplog.records if WARN_FRAGMENT in r.getMessage()]
        assert len(msgs) == 1
        # 5 frontmatter lines + 'Line one.' = line 6, NBSP on line 7
        assert 'line 7' in msgs[0] and 'a.md' in msgs[0]

    def test_frontmatter_value_is_error(self, params, tmp_path):
        blocks = self._run(params, tmp_path, _simple(title=f'A{NB}B'))
        assert isinstance(blocks[0], ErrorBlock)
        assert 'NBSP' in blocks[0].message
        assert 'line 3' in blocks[0].message

    def test_yaml_syntax_nbsp_reports_nbsp_not_malformed(self, params, tmp_path):
        blocks = self._run(params, tmp_path, _simple(status_sep=NB))
        assert isinstance(blocks[0], ErrorBlock)
        assert 'NBSP' in blocks[0].message
        assert 'Malformed' not in blocks[0].message

    def test_both_is_error(self, params, tmp_path):
        blocks = self._run(params, tmp_path, _simple(body=f'a{NB}b', title=f'A{NB}B'))
        assert isinstance(blocks[0], ErrorBlock)

    def test_no_frontmatter_body_warning(self, params, tmp_path, caplog):
        with caplog.at_level(logging.WARNING):
            blocks = self._run(params, tmp_path, f'Just{NB}text.\n')
        assert isinstance(blocks[0], ArtifactBlock)
        assert any('line 1' in r.getMessage() for r in caplog.records if WARN_FRAGMENT in r.getMessage())

    def test_russian_warning(self, params, tmp_path, caplog):
        params['language'] = 'ru'
        with caplog.at_level(logging.WARNING):
            self._run(params, tmp_path, _simple(body=f'a{NB}b'))
        assert any('в содержимом требования' in r.getMessage() for r in caplog.records)


def _cli_project(tmp_path: Path, driver: str, text: str) -> Path:
    sx = tmp_path / '.syntagmax'
    sx.mkdir()
    (sx / 'config.toml').write_text(
        f'base = ".."\n[[input]]\nname = "reqs"\ndir = "reqs"\ndriver = "{driver}"\natype = "REQ"\n'
        '[metamodel]\nfilename = "project.syntagmax"\n',
        encoding='utf-8',
    )
    (sx / 'project.syntagmax').write_text(
        'artifact REQ:\n    id is string\n    attribute contents is mandatory string\n', encoding='utf-8'
    )
    reqs = tmp_path / 'reqs'
    reqs.mkdir()
    (reqs / 'REQ-001.md').write_text(text, encoding='utf-8')
    return tmp_path


class TestWarningsAsErrors:
    @pytest.mark.parametrize('driver,text', [('obsidian', _obsidian(contents=f'a{NB}b')), ('simple-markdown', _simple(body=f'a{NB}b'))])
    def test_contents_nbsp_passes_by_default_and_fails_with_flag(self, tmp_path, driver, text):
        project = _cli_project(tmp_path, driver, text)
        env = {'SYNTAGMAX_HOME': str(tmp_path / '_nohome')}
        base = ['--cwd', str(project), '-f', '.syntagmax/config.toml']
        ok = CliRunner().invoke(rms, base + ['analyze', 'extract'], env=env)
        assert ok.exit_code == 0, ok.output
        bad = CliRunner().invoke(rms, ['--warnings-as-errors'] + base + ['analyze', 'extract'], env=env)
        assert bad.exit_code != 0 or bad.exception is not None
