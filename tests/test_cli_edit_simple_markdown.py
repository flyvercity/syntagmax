# SPDX-License-Identifier: MIT
"""CLI-level tests for the edit commands on a simple-markdown section."""

from pathlib import Path

from click.testing import CliRunner

from syntagmax.cli import rms

NB = '\xa0'

METAMODEL = (
    'artifact REQ:\n'
    '    id is string\n'
    '    attribute contents is mandatory string\n'
    '    attribute status is mandatory string\n'
)


def _project(tmp_path: Path, files: dict[str, bytes], extra_input: str = '') -> Path:
    sx = tmp_path / '.syntagmax'
    sx.mkdir()
    (sx / 'config.toml').write_text(
        'base = ".."\n[[input]]\nname = "sm"\ndir = "reqs"\ndriver = "simple-markdown"\natype = "REQ"\n'
        f'{extra_input}\n[metamodel]\nfilename = "project.syntagmax"\n',
        encoding='utf-8',
    )
    (sx / 'project.syntagmax').write_text(METAMODEL, encoding='utf-8')
    reqs = tmp_path / 'reqs'
    reqs.mkdir()
    for name, data in files.items():
        (reqs / name).write_bytes(data)
    return tmp_path


def _run(project: Path, *args: str, global_args: tuple[str, ...] = ()):
    return CliRunner().invoke(
        rms,
        [*global_args, '--no-git', '--cwd', str(project), *args],
        env={'SYNTAGMAX_HOME': str(project / '_nohome')},
    )


def _read(project: Path, name: str) -> str:
    return (project / 'reqs' / name).read_bytes().decode('utf-8')


SRC = b'---\nid: REQ-001\ntitle: One\n---\nBody one.\n'


class TestEditAttrsSimpleMarkdown:
    def test_add_default_tbd(self, tmp_path):
        p = _project(tmp_path, {'REQ-001.md': SRC})
        r = _run(p, 'edit', 'attrs', '-s', 'sm', '-n', 'status')
        assert r.exit_code == 0, r.output
        assert 'status: TBD' in _read(p, 'REQ-001.md')

    def test_add_skips_existing(self, tmp_path):
        p = _project(tmp_path, {'REQ-001.md': SRC})
        r = _run(p, 'edit', 'attrs', '-s', 'sm', '-n', 'title', '-l', 'Other')
        assert r.exit_code == 0, r.output
        assert 'title: One' in _read(p, 'REQ-001.md')

    def test_metamodel_driven_add(self, tmp_path):
        p = _project(tmp_path, {'REQ-001.md': SRC})
        r = _run(p, 'edit', 'attrs', '-s', 'sm')
        assert r.exit_code == 0, r.output
        assert 'status: TBD' in _read(p, 'REQ-001.md')

    def test_del(self, tmp_path):
        p = _project(tmp_path, {'REQ-001.md': SRC})
        r = _run(p, 'edit', 'attrs', '-s', 'sm', '-o', 'del', '-n', 'title')
        assert r.exit_code == 0, r.output
        content = _read(p, 'REQ-001.md')
        assert 'title' not in content and 'Body one.' in content

    def test_replace(self, tmp_path):
        p = _project(tmp_path, {'REQ-001.md': SRC})
        r = _run(p, 'edit', 'attrs', '-s', 'sm', '-o', 'replace', '-n', 'title', '-l', 'Two')
        assert r.exit_code == 0, r.output
        assert 'title: Two' in _read(p, 'REQ-001.md')

    def test_csv_mapping_with_literal_fallback(self, tmp_path):
        p = _project(tmp_path, {'REQ-001.md': SRC, 'REQ-002.md': b'---\nid: REQ-002\n---\nB.\n'})
        csv_file = tmp_path / 'm.csv'
        csv_file.write_text('id,value\nREQ-001,active\n', encoding='utf-8')
        r = _run(p, 'edit', 'attrs', '-s', 'sm', '-n', 'status', '-l', 'draft', '--csv', str(csv_file))
        assert r.exit_code == 0, r.output
        assert 'status: active' in _read(p, 'REQ-001.md')
        assert 'status: draft' in _read(p, 'REQ-002.md')

    def test_dry_run_writes_nothing(self, tmp_path):
        p = _project(tmp_path, {'REQ-001.md': SRC})
        r = _run(p, 'edit', 'attrs', '-s', 'sm', '-n', 'status', '-l', 'x', '--dry-run')
        assert r.exit_code == 0, r.output
        assert 'DRY-RUN' in r.output
        assert _read(p, 'REQ-001.md').encode('utf-8') == SRC

    def test_field_type_rejected(self, tmp_path):
        p = _project(tmp_path, {'REQ-001.md': SRC})
        r = _run(p, 'edit', 'attrs', '-s', 'sm', '-t', 'field', '-n', 'status', '-l', 'x')
        assert r.exit_code != 0
        assert 'no inline fields' in ' '.join(str(r.exception).split() + r.output.split())
        assert _read(p, 'REQ-001.md').encode('utf-8') == SRC

    def test_markdown_driver_still_rejected(self, tmp_path):
        p = _project(tmp_path, {'REQ-001.md': SRC})
        cfg = p / '.syntagmax' / 'config.toml'
        cfg.write_text(cfg.read_text(encoding='utf-8').replace('simple-markdown', 'markdown'), encoding='utf-8')
        r = _run(p, 'edit', 'attrs', '-s', 'sm', '-n', 'status')
        assert r.exit_code != 0
        assert 'drivers are supported' in str(r.exception) + r.output

    def test_formatting_preserved_crlf_comments_quotes_order(self, tmp_path):
        src = b"---\r\nzeta: 1\r\n# keep me\r\ntitle: 'Quoted'\r\nid: REQ-001\r\n---\r\nBody.\r\nLine 2.\r\n"
        p = _project(tmp_path, {'REQ-001.md': src})
        r = _run(p, 'edit', 'attrs', '-s', 'sm', '-n', 'status', '-l', 'draft')
        assert r.exit_code == 0, r.output
        out = (p / 'reqs' / 'REQ-001.md').read_bytes()
        assert b'\n' not in out.replace(b'\r\n', b'')
        text = out.decode('utf-8')
        assert text.index('zeta') < text.index('# keep me') < text.index("title: 'Quoted'") < text.index('id: REQ-001') < text.index('status: draft')
        assert text.endswith('Body.\r\nLine 2.\r\n')

    def test_contents_only_nbsp_artifact_is_editable(self, tmp_path):
        src = f'---\nid: REQ-001\n---\nBody with{NB}nbsp.\n'.encode('utf-8')
        p = _project(tmp_path, {'REQ-001.md': src})
        r = _run(p, 'edit', 'attrs', '-s', 'sm', '-n', 'status', '-l', 'draft')
        assert r.exit_code == 0, r.output
        assert 'status: draft' in _read(p, 'REQ-001.md')

    def test_frontmatter_nbsp_artifact_not_extracted_or_changed(self, tmp_path):
        src = f'---\nid: REQ-001\ntitle: A{NB}B\n---\nBody.\n'.encode('utf-8')
        p = _project(tmp_path, {'REQ-001.md': src})
        _run(p, 'edit', 'attrs', '-s', 'sm', '-n', 'status', '-l', 'draft')
        assert (p / 'reqs' / 'REQ-001.md').read_bytes() == src


class TestEditIdentificationSimpleMarkdown:
    def test_updates_existing_id_key(self, tmp_path):
        p = _project(tmp_path, {'a.md': b'---\nid: WRONG\ntitle: A\n---\nBody.\n'})
        r = _run(p, 'edit', 'identification', '--all')
        assert r.exit_code == 0, r.output
        content = _read(p, 'a.md')
        assert 'id: REQ-001' in content and 'WRONG' not in content and 'title: A' in content

    def test_filename_derived_id_gets_id_key_and_no_rename(self, tmp_path):
        p = _project(tmp_path, {'my-feature.md': b'---\ntitle: A\n---\nBody.\n'})
        r = _run(p, 'edit', 'identification', '--all')
        assert r.exit_code == 0, r.output
        assert [f.name for f in (p / 'reqs').iterdir()] == ['my-feature.md']
        assert 'id: REQ-001' in _read(p, 'my-feature.md')

    def test_dry_run_writes_nothing(self, tmp_path):
        src = b'---\ntitle: A\n---\nBody.\n'
        p = _project(tmp_path, {'my-feature.md': src})
        r = _run(p, 'edit', 'identification', '--all', '--dry-run')
        assert r.exit_code == 0, r.output
        assert (p / 'reqs' / 'my-feature.md').read_bytes() == src

    def test_crlf_and_bom_preserved(self, tmp_path):
        src = b'\xef\xbb\xbf---\r\ntitle: A\r\n---\r\nBody.\r\n'
        p = _project(tmp_path, {'x.md': src})
        r = _run(p, 'edit', 'identification', '--all')
        assert r.exit_code == 0, r.output
        out = (p / 'reqs' / 'x.md').read_bytes()
        assert out.startswith(b'\xef\xbb\xbf---\r\n') and out.count(b'\xef\xbb\xbf') == 1
        assert b'\n' not in out.replace(b'\r\n', b'')


class TestEditMarkersSimpleMarkdown:
    def test_not_applicable_notice(self, tmp_path):
        p = _project(tmp_path, {'REQ-001.md': SRC})
        r = _run(p, 'edit', 'markers', 'renumber', '--section', 'sm')
        assert r.exit_code == 0, r.output
        assert 'only applicable to the "obsidian" driver' in ' '.join(r.output.split())
        assert _read(p, 'REQ-001.md').encode('utf-8') == SRC
