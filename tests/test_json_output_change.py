# SPDX-License-Identifier: MIT
# Description: Tests for `syntagmax --json change report`.

import json
from pathlib import Path

import git
from click.testing import CliRunner

from json_helpers import load, validate
from syntagmax import json_output as jo
from syntagmax.change_binary import ImageProperties
from syntagmax.change_diff import (
    ArtifactChange,
    ArtifactDiff,
    BinaryArtifactChange,
    FileDiff,
    FileStatus,
    TextBlockDiff,
    TextFragmentChange,
)
from syntagmax.change_render import ChangeReportData, ExtractionError, change_document, change_record_to_dict
from syntagmax.cli import rms

ACTOR = git.Actor('Test', 'test@test.com')


def _artifact_block(contents: str):
    class _Art:
        fields = {'contents': contents, 'status': 'draft'}

    class _Blk:
        artifact = _Art()

    return _Blk()


def _data() -> ChangeReportData:
    return ChangeReportData(
        base_revision='A',
        target_revision='B',
        generated_at='2026-11-28 10:00 UTC',
        record_name='reqs',
        file_diffs=[FileDiff('a.md', FileStatus.MODIFIED), FileDiff('b.md', FileStatus.RENAMED, old_path='c.md')],
        artifact_diff=ArtifactDiff(
            added=[('REQ-3', 'REQ', _artifact_block('Новый'), 'a.md')],
            removed=[('REQ-2', 'REQ', _artifact_block('Old'), 'b.md')],
            modified=[
                ArtifactChange('REQ-1', 'REQ', {'status': ('draft', 'active'), '_parents': (['A'], [])}, True, 'old text', 'new text', 'a.md')
            ],
        ),
        text_diff=TextBlockDiff(
            added=[TextFragmentChange(FileStatus.ADDED, 'a.md', None, 'text', None, (1, 2))],
            removed=[],
            modified=[],
        ),
        binary_diff=[
            BinaryArtifactChange('IMG-1', 'IMG', 'img/a.png', True, 'aa', 'bb', ImageProperties(10, 1, 2), ImageProperties(12, 1, 3), {'title': ('x', 'y')})
        ],
        extraction_errors=[ExtractionError('bad.md', 'boom', '--- a\n+++ b')],
    )


def test_record_to_dict_full_validates():
    doc = change_document([change_record_to_dict(_data())], 'A', 'B', 'now')
    validate(json.loads(jo.dumps(doc)), 'change')
    rec = doc['records'][0]
    assert rec['summary']['artifacts_added'] == 1 and rec['summary']['binary_modified'] == 1
    assert rec['artifacts']['added'][0]['fields']['contents'] == 'Новый'
    mod = rec['artifacts']['modified'][0]
    assert mod['changed_fields']['status'] == {'before': 'draft', 'after': 'active'}
    assert mod['before_text'] == 'old text' and mod['after_text'] == 'new text'
    assert rec['file_diffs'][1] == {'path': 'b.md', 'status': 'renamed', 'old_path': 'c.md'}
    assert rec['binary_artifacts'][0]['file_path'] == 'img/a.png'  # referenced by path, not embedded
    assert rec['binary_artifacts'][0]['status'] == 'modified_binary'
    assert rec['extraction_errors'][0]['fallback_diff'] == '--- a\n+++ b'


def test_record_to_dict_summary_omits_content():
    doc = change_document([change_record_to_dict(_data(), summary=True)], 'A', 'B', 'now', summary=True)
    validate(json.loads(jo.dumps(doc)), 'change')
    text = jo.dumps(doc)
    for forbidden in ('Новый', 'old text', 'new text', 'fallback_diff', '"before"', '"after"'):
        assert forbidden not in text
    assert doc['summary'] is True
    assert doc['records'][0]['artifacts']['added'][0]['id'] == 'REQ-3'


def test_empty_document_validates():
    validate(json.loads(jo.dumps(change_document([], 'A', 'B', 'now'))), 'change')


def _multi_record_repo(tmp_path: Path) -> Path:
    repo = git.Repo.init(tmp_path)
    sdir = tmp_path / '.syntagmax'
    sdir.mkdir()
    (tmp_path / '.gitignore').write_text('.syntagmax/worktrees/\n', encoding='utf-8')
    (sdir / 'config.toml').write_text(
        'base = ".."\n\n[[input]]\nname = "one"\ndir = "ONE"\ndriver = "obsidian"\natype = "REQ"\nmarker = "REQ"\n\n'
        '[[input]]\nname = "two"\ndir = "TWO"\ndriver = "obsidian"\natype = "REQ"\nmarker = "REQ"\n\n[metamodel]\nfilename = "project.syntagmax"\n',
        encoding='utf-8',
    )
    (sdir / 'project.syntagmax').write_text('artifact REQ:\n    id is string\n    attribute contents is mandatory string\n', encoding='utf-8')
    for d, rid in (('ONE', 'REQ-1'), ('TWO', 'REQ-2')):
        (tmp_path / d).mkdir()
        (tmp_path / d / f'{rid}.md').write_text(f'[REQ]\nOriginal {d}\n[id] {rid}\n', encoding='utf-8')
    repo.index.add(['.gitignore', '.syntagmax/config.toml', '.syntagmax/project.syntagmax', 'ONE/REQ-1.md', 'TWO/REQ-2.md'])
    repo.index.commit('c1', author=ACTOR)
    for d, rid in (('ONE', 'REQ-1'), ('TWO', 'REQ-2')):
        (tmp_path / d / f'{rid}.md').write_text(f'[REQ]\nChanged Привет {d}\n[id] {rid}\n', encoding='utf-8')
    repo.index.add(['ONE/REQ-1.md', 'TWO/REQ-2.md'])
    repo.index.commit('c2', author=ACTOR)
    return tmp_path


def _run(repo_path: Path, *args: str, base: str = 'HEAD~1', target: str = 'HEAD', global_args: tuple[str, ...] = ('--json',)):
    return CliRunner().invoke(rms, [*global_args, '--cwd', str(repo_path), 'change', 'report', '--base', base, '--target', target, *args])


def test_console_multi_record_single_document(tmp_path: Path):
    repo = _multi_record_repo(tmp_path)
    result = _run(repo, '--output', 'console', global_args=('--json', '--log', 'debug'))
    assert result.exit_code == 0, result.output
    doc = json.loads(result.stdout)
    validate(doc, 'change')
    assert sorted(r['record_name'] for r in doc['records']) == ['one', 'two']
    assert '--- ' not in result.stdout
    assert 'Привет' in result.stdout


def test_per_record_files_in_output_directory(tmp_path: Path):
    repo = _multi_record_repo(tmp_path)
    out = tmp_path / 'out'
    result = _run(repo, '--output', str(out))
    assert result.exit_code == 0, result.output
    files = sorted(out.glob('*.json'))
    assert len(files) == 2 and not list(out.glob('*.md'))
    for f in files:
        doc = load(f)
        validate(doc, 'change')
        assert len(doc['records']) == 1


def test_default_directory_and_single(tmp_path: Path):
    repo = _multi_record_repo(tmp_path)
    result = _run(repo, '--single')
    assert result.exit_code == 0, result.output
    files = list((tmp_path / '.syntagmax' / 'outputs' / 'change').glob('change-*.json'))
    assert len(files) == 1
    assert len(load(files[0])['records']) == 2


def test_single_explicit_file_used_as_given(tmp_path: Path):
    repo = _multi_record_repo(tmp_path)
    out = tmp_path / 'x' / 'all.json'
    result = _run(repo, '--single', '--output', str(out))
    assert result.exit_code == 0, result.output
    assert len(load(out)['records']) == 2


def test_summary_omits_content(tmp_path: Path):
    repo = _multi_record_repo(tmp_path)
    result = _run(repo, '--summary', '--output', 'console')
    doc = json.loads(result.stdout)
    validate(doc, 'change')
    assert doc['summary'] is True
    assert 'Original' not in result.stdout and 'before_text' not in result.stdout


def test_no_changes_emits_zero_counter_records(tmp_path: Path):
    repo = _multi_record_repo(tmp_path)
    # A commit touching only a file outside every input record: the reports have nothing to show.
    (tmp_path / 'unrelated.txt').write_text('x', encoding='utf-8')
    git_repo = git.Repo(tmp_path)
    git_repo.index.add(['unrelated.txt'])
    git_repo.index.commit('c3', author=ACTOR)

    result = _run(repo, '--output', 'console')
    assert result.exit_code == 0, result.output
    doc = json.loads(result.stdout)
    validate(doc, 'change')
    assert sorted(r['record_name'] for r in doc['records']) == ['one', 'two']
    assert 'No changes detected' in result.stderr
    assert 'No changes detected' not in result.stdout

    out = tmp_path / 'nc'
    result = _run(repo, '--output', str(out))
    assert result.exit_code == 0, result.output
    files = list(out.glob('change-*.json')) or list(out.glob('*.json'))
    assert len(files) == 2
    for f in files:
        validate(load(f), 'change')


def test_markdown_default_unchanged(tmp_path: Path):
    repo = _multi_record_repo(tmp_path)
    result = _run(repo, global_args=())
    assert result.exit_code == 0, result.output
    out = tmp_path / '.syntagmax' / 'outputs' / 'change'
    assert list(out.glob('*.md')) and not list(out.glob('*.json'))
