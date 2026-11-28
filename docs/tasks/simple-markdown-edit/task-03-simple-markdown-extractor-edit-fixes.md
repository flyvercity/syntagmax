---
generated-by: "Split Tasks"
source: docs/specs/simple-markdown-edit.md
generated-at: 2026-11-28T14:00:00Z
inputs-ready: false
completed: false
status: not-started
---

# Task 03: Fix CRLF and BOM handling in SimpleMarkdownExtractor edit methods

- [ ] **Completion**
- **Source spec**: `docs/specs/simple-markdown-edit.md`
- **Depends on**: `task-02-nbsp-simple-markdown.md` (same file)
- **Blocks**: `task-04-edit-gate-and-markers-notice.md`, `task-05-cli-tests-simple-markdown.md`
- **Parallelism**: Run sequentially after task 02 (same file).

## Objective
Make `update_artifacts` and `update_artifact_attributes` preserve CRLF/LF line endings (also in the frontmatter that ruamel rewrites) and a UTF-8 BOM, so requirement 5 holds.

## Scope & Traceability
- **Requirements / acceptance criteria**: Requirements 5, 6 (extractor level).
- **Testing & risk strategy items**: Formatting preservation (comments, quote style, key order, CRLF, BOM, body untouched).
- **Out of scope**: Command gate (task 04); reserved-key policy and no-frontmatter `del` behaviour (deferred recommendations E3 in the critique).

## Implementation Guidance
- **Files to create or modify**:
  - `src/syntagmax/extractors/simple_markdown.py`: add a helper `_read_raw(filepath) -> tuple[str, bool]` that reads `filepath.read_bytes()`, decodes `utf-8`, strips a leading `\ufeff` and returns `(text, had_bom)`; no newline translation. Use it in both `update_artifacts` and `update_artifact_attributes`. `_roundtrip_frontmatter` already detects `\r\n` via `'\r\n' in text`. In `_serialize_frontmatter`, after ruamel dumps, replace `'\n'` with `newline` in `yaml_text` when `newline == '\r\n'` (ruamel emits `\n`; make sure not to double-convert). `update_artifacts` writes with `filepath.write_bytes((BOM if had_bom else '') + text)` encoded utf-8 (or `open(..., 'w', encoding='utf-8', newline='')`). `update_artifact_attributes` returns the text with BOM prefixed when `had_bom` (the caller writes with `newline=''` already).
  - `tests/test_simple_markdown_editing.py`: extend with CRLF, BOM and CRLF+BOM cases for `update_artifacts` and `update_artifact_attributes`.
- **Data/API/UI behaviour**: Returned content for `update_artifact_attributes` must contain exact original bytes outside the edited frontmatter lines. BOM is retained if present, never added.
- **Established patterns to follow**: Existing tests in `tests/test_simple_markdown_editing.py`; `tests/test_edit_attrs.py::test_line_ending_preservation_crlf` for the obsidian pattern.
- **Constraints and non-goals**: Do not change ruamel configuration beyond newline handling. Files are never renamed.

## Verification Requirements
- **Automated tests**: Extend `tests/test_simple_markdown_editing.py`: (a) CRLF file with comments and quoted values -> after add/del/replace and `update_artifacts`, no bare `\n` remains (`re.search(r"(?<!\r)\n", out)` is None) and comments/quotes survive; (b) BOM file -> output starts with `\ufeff---` and has exactly one frontmatter block; (c) LF file unchanged apart from the edit; (d) body bytes identical.
- **Manual / integration checks**: Round-trip a sample file through `update_artifact_attributes` with an empty delta and compare bytes where the file is already ruamel-normalised.
- **Risk coverage**: Requirement 5 (CRLF, BOM) round-trip risk.
- **Demo command**: `uv run pytest tests/test_simple_markdown_editing.py -q`
- **Expected result**: All pass, including the new CRLF/BOM cases.

## Handoff Notes
Tasks 04 and 05 depend on edits being byte-safe.
