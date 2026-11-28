---
generated-by: "Split Tasks"
source: docs/specs/simple-markdown-edit.md
generated-at: 2026-11-28T14:00:00Z
inputs-ready: false
completed: false
status: not-started
---

# Task 02: NBSP checks in the simple-markdown extractor

- [ ] **Completion**
- **Source spec**: `docs/specs/simple-markdown-edit.md`
- **Depends on**: `task-01-nbsp-markdown-split.md`
- **Blocks**: `task-05-cli-tests-simple-markdown.md`, `task-06-docs-and-changelog.md`
- **Parallelism**: Run sequentially after task 01 (shared test file conventions and catalog); touches `simple_markdown.py`, so also sequential with task 03.

## Objective
Make `SimpleMarkdownExtractor.extract_blocks_from_file` report NBSP in the raw frontmatter text as an `ErrorBlock` (checked before YAML parsing) and NBSP in the body as a localized warning, keeping the artifact.

## Scope & Traceability
- **Requirements / acceptance criteria**: Requirements 8, 9, 10, 11 (simple-markdown part).
- **Testing & risk strategy items**: NBSP matrix for simple-markdown; NBSP in a YAML syntax position yields the NBSP error, not the malformed-YAML error; `--warnings-as-errors` escalation; ru warning.
- **Out of scope**: Edit-method CRLF/BOM fixes (task 03).

## Implementation Guidance
- **Files to create or modify**:
  - `src/syntagmax/extractors/simple_markdown.py` (`extract_blocks_from_file`): after reading text, run `_FRONTMATTER_RE.match(text)`. If it matches and `'\xa0' in match.group(1)` -> compute `line = 1 + text[:text.index('\xa0')].count('\n')` and return `[ErrorBlock(message=_("Non-breaking space (NBSP) detected in requirement at line {line} in {file}").format(line=line, file=filepath), raw_text=text)]` (existing msgid, already localized; also `lg.error` it like the markdown driver). Do this before `_parse_frontmatter`. After a successful parse, if the body (`body`) contains NBSP -> `lg.warning(_("Non-breaking space (NBSP) detected in contents of requirement at line {line} in {file}").format(...))` with `line = 1 + text[:text.index('\xa0', body_start)].count('\n')` (use the match end of group 1 to find the body start; simplest: index of the first NBSP in `text` after the closing `---`). Reuse the msgid added in task 01.
  - `tests/test_nbsp_handling.py`: add the simple-markdown matrix.
- **Data/API/UI behaviour**: Files without frontmatter: whole text is body, so NBSP there is a warning. A file whose frontmatter is not a dict is treated as no frontmatter (existing behaviour); NBSP then counts as contents.
- **Established patterns to follow**: `ErrorBlock` return pattern already used in this file; `tests/test_simple_markdown_extractor.py` fixtures.
- **Constraints and non-goals**: Other malformed YAML keeps the existing "Malformed YAML frontmatter" error. No change to ID/atype handling.

## Verification Requirements
- **Automated tests**: `tests/test_nbsp_handling.py` simple-markdown cases: (a) NBSP only in body -> `ArtifactBlock`, warning with correct line; (b) NBSP in a frontmatter value (`title: A\xa0B`) -> `ErrorBlock` NBSP message; (c) `status:\xa0draft` (YAML-syntax NBSP) -> `ErrorBlock` with the NBSP message, not the malformed message; (d) both -> `ErrorBlock`; (e) none -> clean; (f) no-frontmatter file with body NBSP -> warning; (g) ru warning; (h) `--warnings-as-errors` exits non-zero.
- **Manual / integration checks**: Check the reported line numbers manually against a 5-line sample file.
- **Risk coverage**: NBSP location contract; YAML-syntax NBSP ordering.
- **Demo command**: `uv run pytest tests/test_nbsp_handling.py tests/test_simple_markdown_extractor.py -q`
- **Expected result**: All pass; the reported line equals the physical line of the first NBSP.

## Handoff Notes
Edits to `simple_markdown.py` here and in task 03 are in different methods but the same file: do not run in parallel.
