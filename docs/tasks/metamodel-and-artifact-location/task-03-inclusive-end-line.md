---
generated-by: "Split Tasks"
source: docs/specs/metamodel-and-artifact-location.md
generated-at: 2026-12-25T11:30:00+02:00
inputs-ready: false
completed: false
status: not-started
---

# Task 03: Inclusive end line in the markdown extractor

- [ ] **Completion**
- **Source spec**: `docs/specs/metamodel-and-artifact-location.md`
- **Depends on**: `None`
- **Blocks**: `task-04-location-view-capabilities.md`
- **Parallelism**: `Safe with tasks 01 and 02 (disjoint files)`

## Objective
Record, on each markdown/obsidian `LineLocation`, the inclusive last line of the artifact (`content_end`) without changing `loc_lines`.

## Scope & Traceability
- **Requirements / acceptance criteria**: R13, R16; seed criterion 3.
- **Testing & risk strategy items**: per-terminator matrix incl. CRLF; ipynb `loc_cell` regression (critique E1); write-seam regression.
- **Out of scope**: API mapping (task 04); changing `loc_lines`; text extractor (already inclusive).

## Implementation Guidance
- **Files to create or modify**:
  - `src/syntagmax/artifact.py`: `LineLocation.__init__(self, loc_file, loc_lines, content_end: int | None = None)`; store `self.content_end`. `NotebookLocation.__init__` keeps its signature and calls `super().__init__(loc_file, loc_lines)`.
  - `src/syntagmax/extractors/markdown.py`: in `_extract_blocks_from_markdown`, after `segment` is sliced and before the newline fix-up, compute `content_end = start_line + segment.rstrip('\r\n').count('\n')`. Pass it to `_process_segment` as a new keyword parameter `content_end: int | None = None`. In `_process_segment`, after `artifact = builder.build()`, `if content_end is not None and type(artifact.location) is LineLocation: artifact.location.content_end = content_end` (import `LineLocation` locally as the module already does). Do **not** change the `location_builder` signature or the ipynb builder.
  - `tests/test_extractors.py` or a new `tests/test_markdown_content_end.py`: tests below.
- **Data/API behaviour**: `content_end` is 1-based and inclusive. Probe results to reproduce (marker `SYS` in `example/obsidian-driver`, format `[SYS]` text, `[id] X`): blank-line-terminated artifact starting at line 4, last content line 7 gives `loc_lines == (4, 8)` and `content_end == 7`; heading-terminated artifact starting at 18, last line 20 gives `(18, 21)` and `content_end == 20`; YAML-terminated starting 10, closing fence line 16 gives `(10, 16)` and 16; EOF without trailing newline gives `loc_lines[1] == content_end`.
- **Established patterns to follow**: existing `LineLocation` consumers use `loc_lines` only (`analyse.py`, `git_utils.py`, markdown write paths) and must stay untouched.
- **Constraints**: `type(...) is LineLocation` (exact), never `isinstance`.

## Verification Requirements
- **Automated tests**: build a `MarkdownExtractor` for an obsidian record the way `tests/test_extractors.py` does (follow its helper), call `_extract_blocks_from_markdown` / `extract_blocks_from_file` on a `tmp_path` file containing one artifact per terminator kind (YAML, `[/SYS]`, blank line, heading, next marker, EOF with and without trailing newline) and a CRLF variant of the same text. Assert `content_end` equals the actual last line of each artifact and `loc_lines` equals the pre-change values (characterization). Add: `tests/test_ipynb_extractor.py` assertion that `loc_cell` equals the cell index and `content_end` is not set on `NotebookLocation`. Add a write-seam regression: `edit` (via `Session`) and `delete` on a blank-line-terminated artifact in a multi-artifact file leave neighbouring artifacts intact (reuse `_copy_example_project`-style helper; place in `tests/test_api.py` only if task 04 is not editing it concurrently, otherwise in the new test file).
- **Manual / integration checks**: re-run the probe from the spec Background; compare the printed ranges.
- **Risk coverage**: off-by-one drift; ipynb corruption; CRLF.
- **Demo command**: `uv run pytest tests/test_extractors.py tests/test_ipynb_extractor.py tests/test_marked_fragments.py tests/test_artifact.py -q`
- **Expected result**: all existing tests plus new ones pass.

## Handoff Notes
Task 04 reads `location.content_end` (may be `None`; fall back to `loc_lines[1]`).
