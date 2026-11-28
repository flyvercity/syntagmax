---
generated-by: "Split Tasks"
source: docs/specs/simple-markdown-edit.md
generated-at: 2026-11-28T14:00:00Z
inputs-ready: false
completed: false
status: not-started
---

# Task 01: NBSP split in the Obsidian/markdown extractor

- [ ] **Completion**
- **Source spec**: `docs/specs/simple-markdown-edit.md`
- **Depends on**: `None`
- **Blocks**: `task-02-nbsp-simple-markdown.md` (shares `messages.po`), `task-06-docs-and-changelog.md`
- **Parallelism**: Run sequentially before task 02 (shared `.po`/`.mo` files); safe with tasks 03 and 04.

## Objective
In `MarkdownExtractor._process_segment`, treat NBSP found outside the artifact contents (YAML text, inline field markers and text, tags) as an error and NBSP found only in the contents as a localized warning; the artifact is kept in the latter case.

## Scope & Traceability
- **Requirements / acceptance criteria**: Requirements 8, 9, 10 (Obsidian/markdown part).
- **Testing & risk strategy items**: NBSP matrix (attrs only, contents only, both, neither) for the markdown driver; `--warnings-as-errors` escalation; localization (ru); realistic samples (risk: mis-attributing NBSP location); `.mo` compilation and ruff.
- **Out of scope**: Simple-markdown NBSP (task 02); changing the text of the existing attribute error message.

## Implementation Guidance
- **Files to create or modify**:
  - `src/syntagmax/extractors/markdown.py` (`_process_segment`, currently `if '\xa0' in segment:` at about line 470): replace by a split check. `contents` is already extracted as `req.get('req.contents.text')`; it is a verbatim substring of `segment` (joined `CONTENT_LINE` tokens). Compute `rest = segment.replace(contents, '', 1) if contents and contents in segment else segment`. If `'\xa0' in rest` -> existing error (same `_()` msgid, same `ErrorBlock`). Elif `'\xa0' in contents` -> `lg.warning(_("Non-breaking space (NBSP) detected in contents of requirement at line {line} in {file}").format(line=start_line, file=filepath))` and continue building the artifact. Conservative fallback: when `contents` cannot be located in `segment`, treat any NBSP as an error.
  - `src/syntagmax/resources/locales/en/LC_MESSAGES/messages.po` and `.../ru/LC_MESSAGES/messages.po`: add the new msgid next to the existing NBSP entry (about line 392/394); ru msgstr `Обнаружен неразрывный пробел (NBSP) в содержимом требования на строке {line} в {file}`. Edit byte-safely (check CRLF with `file`/`grep -c $'\r'` first and preserve it).
  - Compile catalogs: `uv run pybabel compile -d src/syntagmax/resources/locales` and include both `.mo` files in the commit.
  - `tests/test_nbsp_handling.py` (new): markdown-driver cases.
- **Data/API/UI behaviour**: The warning goes through `lg.warning`, so `--warnings-as-errors` escalates it in the CLI result callback. The `{line}` value is the segment start line (`start_line`), as for the existing error.
- **Established patterns to follow**: `extractors/markdown.py` error path; `tests/test_cli_log_level.py` for warnings-as-errors; `tests/test_i18n.py` for ru catalog checks.
- **Constraints and non-goals**: Keep the attribute error message text unchanged. Do not alter parsing or grammar.

## Verification Requirements
- **Automated tests**: `tests/test_nbsp_handling.py`: build a project with an obsidian section and call the extractor via `ObsidianExtractor(...).extract_blocks_from_file`. Cases: (a) NBSP in `[REQ]` free text only -> `ArtifactBlock`, one warning (caplog) containing line and file; (b) NBSP in YAML `attrs` value -> `ErrorBlock`; (c) NBSP in an inline field text (`[title] A\xa0B`) -> `ErrorBlock`; (d) both -> `ErrorBlock`; (e) none -> `ArtifactBlock`, no warning; (f) ru language: warning text is Russian (switch language as `tests/test_i18n.py` does); (g) `rms --warnings-as-errors analyze extract` on a contents-only NBSP project exits non-zero while the artifact is still extracted (use `CliRunner` pattern from `tests/test_cli_log_level.py`).
- **Manual / integration checks**: Run `uv run syntagmax edit attrs` is covered in task 05; here confirm `uv run ruff check src/syntagmax/extractors/markdown.py`.
- **Risk coverage**: Mis-attribution of NBSP location; warning noise (accepted by design); localization omissions.
- **Demo command**: `uv run pytest tests/test_nbsp_handling.py tests/test_i18n.py -q`
- **Expected result**: All new and existing tests pass; no new ruff errors.

## Handoff Notes
Task 02 reuses the existing attribute-error msgid and must not edit the `.po` files concurrently. Task 05 relies on the contents-only NBSP artifact being extracted.
