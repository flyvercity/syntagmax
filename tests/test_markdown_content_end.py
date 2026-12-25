# SPDX-License-Identifier: MIT

# Author: Boris Resnick
# Created: 2026-12-25
# Description: Tests for the inclusive artifact end line (LineLocation.content_end) of the markdown/obsidian extractor.

import pytest

from syntagmax.artifact import Artifact, LineLocation
from syntagmax.config import Config, InputRecord
from syntagmax.extractors.obsidian import ObsidianExtractor
from syntagmax.params import Params

# Artifacts of every terminator kind in one file (1-based line numbers):
#  4-7   blank-line terminated        (loc_lines end 8, last line 7)
#  10-16 YAML terminated
#  18-20 heading terminated           (loc_lines end 21, last line 20)
#  22-25 [/REQ] terminated (inclusive of the closing tag)
#  27-29 next-marker terminated       (loc_lines end 30, the next marker)
#  30-33 EOF terminated
TEXT = """# Title
intro

[REQ]
text one
line two
[id] REQ-901

prose between
[REQ]
text yaml
[id] REQ-902
```yaml
attrs:
  status: draft
```
after yaml
[REQ]
tail
[id] REQ-903
# Heading
[REQ]
closed
[id] REQ-904
[/REQ]
plain text
[REQ]
text five
[id] REQ-905
[REQ]
last
no newline
[id] REQ-906"""

EXPECTED = {
    'REQ-901': (4, 7),
    'REQ-902': (10, 16),
    'REQ-903': (18, 20),
    'REQ-904': (22, 25),
    'REQ-905': (27, 29),
    'REQ-906': (30, 33),
}


@pytest.fixture
def params():
    return Params(verbose=False, render_tree=False, ai=False, cwd='.', no_git=True, allow_dirty_worktree=True, suppress_tracing=True)


def _extractor(params, tmp_path) -> ObsidianExtractor:
    cfg_path = tmp_path / 'config.toml'
    cfg_path.write_text('base = "."\n[[input]]\nname = "requirements"\ndir = "REQ"\ndriver = "obsidian"\natype = "REQ"\n', encoding='utf-8')
    config = Config(params=params, config_filename=cfg_path)
    record = InputRecord(name='requirements', dir='REQ', record_base=tmp_path, filepaths=[], driver='obsidian', default_atype='REQ', marker='REQ')
    return ObsidianExtractor(config, record, config.metamodel)


def _locations(artifacts) -> dict[str, LineLocation]:
    return {a.aid: a.location for a in artifacts if a.aid.startswith('REQ-9')}


def _artifacts(blocks) -> list[Artifact]:
    from syntagmax.blocks import ArtifactBlock

    return [b.artifact for b in blocks if isinstance(b, ArtifactBlock)]


def _numbered(text: str) -> str:
    return '\n'.join(f'{i}: {line}' for i, line in enumerate(text.split('\n'), 1))


def _assert_ranges(locations: dict[str, LineLocation]):
    assert set(locations) == set(EXPECTED), _numbered(TEXT)
    for aid, (start, end) in EXPECTED.items():
        loc = locations[aid]
        assert loc.loc_lines[0] == start, aid
        assert loc.content_end == end, aid


def test_content_end_for_every_terminator_kind(params, tmp_path):
    extractor = _extractor(params, tmp_path)
    blocks = extractor._extract_blocks_from_markdown(tmp_path / 'REQ' / 'multi.md', TEXT)
    _assert_ranges(_locations(_artifacts(blocks)))


def test_content_end_with_trailing_newline_at_eof(params, tmp_path):
    extractor = _extractor(params, tmp_path)
    blocks = extractor._extract_blocks_from_markdown(tmp_path / 'REQ' / 'multi.md', TEXT + '\n')
    _assert_ranges(_locations(_artifacts(blocks)))


def test_content_end_with_crlf_input(params, tmp_path):
    # Raw CRLF text goes straight to the block parser (read_text would normalise it).
    extractor = _extractor(params, tmp_path)
    blocks = extractor._extract_blocks_from_markdown(tmp_path / 'REQ' / 'multi.md', TEXT.replace('\n', '\r\n'))
    artifacts = _artifacts(blocks)
    locations = _locations(artifacts)
    assert set(locations) == set(EXPECTED)
    for aid, (start, end) in EXPECTED.items():
        assert locations[aid].loc_lines[0] == start, aid
        assert locations[aid].content_end == end, aid


def test_loc_lines_semantics_unchanged(params, tmp_path):
    # Characterization: diagnostics and the write seam depend on the current loc_lines end.
    extractor = _extractor(params, tmp_path)
    blocks = extractor._extract_blocks_from_markdown(tmp_path / 'REQ' / 'multi.md', TEXT)
    locations = _locations(_artifacts(blocks))
    assert locations['REQ-901'].loc_lines == (4, 8)  # one past the artifact (blank-line terminated)
    assert locations['REQ-902'].loc_lines == (10, 16)
    assert locations['REQ-903'].loc_lines == (18, 21)  # one past the artifact (heading terminated)


def test_edit_and_delete_keep_neighbours_intact(params, tmp_path):
    extractor = _extractor(params, tmp_path)
    req_dir = tmp_path / 'REQ'
    req_dir.mkdir()
    path = req_dir / 'multi.md'
    path.write_text(TEXT, encoding='utf-8')

    artifacts, _ = extractor.extract_from_file(path)
    by_id = {a.aid: a for a in artifacts}
    extractor.delete_artifact(by_id['REQ-901'])

    remaining, _ = extractor.extract_from_file(path)
    ids = {a.aid for a in remaining}
    assert 'REQ-901' not in ids
    assert {'REQ-902', 'REQ-903', 'REQ-904', 'REQ-905', 'REQ-906'} <= ids
    assert 'prose between' in path.read_text(encoding='utf-8')
