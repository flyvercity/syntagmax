# Code Review: `simple-markdown-edit` (commit `49e2598`)

**Reviewed**: 2026-11-28
**Author**: Boris Resnick
**Branch**: `multiple-vg-issues` (commit `49e25982b6731729c40ca07df6304eafff2804b9`)
**Spec**: `docs/specs/simple-markdown-edit.md`
**Decision**: **APPROVE** with comments

## QA & Verification Guidance
- **Risk Assessment & Migration Notes**: Low risk. No schema, config format, or breaking CLI changes. Existing Obsidian projects with NBSPs only inside artifact `contents` will now emit warnings (escalatable with `--warnings-as-errors`) instead of `ErrorBlock` failures. Compiled `.mo` locale files (`en`, `ru`) are updated alongside `.po` catalogs.
- **Behavioral Changes to Verify**:
  1. `syntagmax edit attrs` now accepts sections with `driver = "simple-markdown"` for `--type attr` (default), including `add`, `del`, `replace`, `--csv`, metamodel-driven mandatory add, and `--dry-run`.
  2. `syntagmax edit attrs --type field` on a `simple-markdown` section fails with `FatalError` (`no inline fields`).
  3. `syntagmax edit markers renumber --section <name>` on a non-`obsidian` section prints a "not applicable" notice and exits cleanly without modifying files.
  4. `simple-markdown` edits (`edit attrs` and `edit identification`) preserve CRLF/LF line endings, leading UTF-8 BOM, frontmatter comments, quote style, key order, and body text; filename-derived IDs receive an `id` key in frontmatter without renaming files.
  5. NBSP in attributes/frontmatter remains an `ErrorBlock` (including YAML syntax positions such as `key:\xa0value` in `simple-markdown`); NBSP only in `contents`/body emits a localized warning (`en`/`ru`) and keeps the artifact extractable and editable.
- **Testing Hints for QA**:
  1. Run `syntagmax edit attrs -s <sm_section> -n status` and `--type field` on a `simple-markdown` section with CRLF + UTF-8 BOM files.
  2. Run `syntagmax --lang ru --warnings-as-errors analyze extract` on both `obsidian` and `simple-markdown` files containing NBSP in `contents` versus attributes.
  3. Run `syntagmax edit markers renumber --section <sm_section>` and verify no files are modified and the notice is printed.

## Technical Summary
Commit `49e2598` cleanly implements `docs/specs/simple-markdown-edit.md`: it enables `simple-markdown` in `edit attrs` (rejecting `--type field`), adds an explicit non-applicable notice in `edit markers`, fixes CRLF/UTF-8 BOM round-tripping in `SimpleMarkdownExtractor`, and splits NBSP handling into attribute errors vs localized contents warnings for both `obsidian`/`markdown` and `simple-markdown`. All 135 tests in the new and modified test suites pass, and `ruff check` reports zero issues on all changed Python files.

## Findings

### CRITICAL
None

### HIGH
None

### MEDIUM
1. **Substring-based NBSP exclusion in `src/syntagmax/extractors/markdown.py` (lines 471–480)**
   `_process_segment` isolates non-contents text via `non_contents = segment.replace(contents, '', 1)` when `contents and contents in segment`. While `contents` currently preserves `CONTENT_LINE` verbatim and precedes `field*` in `src/syntagmax/extractors/markdown.lark`, any future transformer normalization or whitespace stripping that causes `contents` to differ from its exact slice in `segment` will fail the `contents in segment` check, fall back to `non_contents = segment`, and misclassify a contents-only NBSP as an `ErrorBlock`. Checking `yaml_text`, `fields`, and the tag/marker lines directly (as outlined in the spec) would avoid depending on exact substring identity.

2. **Case-sensitive `add` and `null`-valued attributes in `src/syntagmax/extractors/simple_markdown.py` (lines 185–188, 269–270)**
   Now that `edit attrs` is enabled for `simple-markdown` via `src/syntagmax/edit_attrs.py`, two pre-existing behaviors in `SimpleMarkdownExtractor` are user-visible:
   - `update_artifact_attributes` checks `if attr_name not in data:` case-sensitively for `operation == 'add'`, whereas `_artifact_has_attr`, `del`, and `replace` all match keys case-insensitively.
   - `extract_blocks_from_file` skips frontmatter keys whose value is `None` (`status: null` or `status:`), so `_artifact_has_attr` returns `False` on `add`, while `update_artifact_attributes` sees `attr_name in data` and leaves the key untouched, yet `edit_attrs.py` counts the artifact as modified.

### LOW
1. **NBSP on opening `---` fence line in `src/syntagmax/extractors/simple_markdown.py` (lines 232–237)**
   `_FRONTMATTER_RE` (`^---[ \t]*\r?\n`) does not match if an NBSP appears on the opening `---` delimiter line (`---\xa0\n`), causing it to fall through to the no-frontmatter body-warning path rather than an NBSP error.
2. **`edit attrs -o del` on frontmatter-less `simple-markdown` file in `src/syntagmax/extractors/simple_markdown.py` (lines 182–220)**
   Deleting a non-existent attribute from a `simple-markdown` file that has no frontmatter still runs `_roundtrip_frontmatter` and `_serialize_frontmatter`, which prepends an empty `---\n{}\n---\n` block.

## Validation Results

| Check | Result | Notes |
|---|---|---|
| Lint (`uv run ruff check`) | Pass (changed files) / Baseline (repo) | 0 errors on all 9 changed Python files; 11 pre-existing errors in `tests/test_blocks.py`, `tests/test_change_binary.py`, `tests/test_change_worktree.py`, `tests/test_cli_publish.py`, `tests/test_extract.py` |
| Targeted Tests (`uv run pytest ... -q`) | Pass | 135 passed across `tests/test_cli_edit_simple_markdown.py`, `tests/test_edit_attrs.py`, `tests/test_edit_markers.py`, `tests/test_nbsp_handling.py`, `tests/test_simple_markdown_editing.py` |
| Full Test Suite (`uv run pytest tests -q`) | Baseline | 1283 passed, 12 failed (all 12 pre-existing in `tests/test_change_baseline.py` due to missing git committer identity in test environment) |

## Files Reviewed
- `CHANGELOG.md` (Modified)
- `README.md` (Modified)
- `docs/reference/CLI.md` (Modified)
- `docs/reference/configuration.md` (Modified)
- `docs/reference/obsidian.md` (Modified)
- `docs/specs/simple-markdown-edit.md` (Modified)
- `docs/tasks/simple-markdown-edit/task-01-nbsp-markdown-split.md` (Modified)
- `docs/tasks/simple-markdown-edit/task-02-nbsp-simple-markdown.md` (Modified)
- `docs/tasks/simple-markdown-edit/task-03-simple-markdown-extractor-edit-fixes.md` (Modified)
- `docs/tasks/simple-markdown-edit/task-04-edit-gate-and-markers-notice.md` (Modified)
- `docs/tasks/simple-markdown-edit/task-05-cli-tests-simple-markdown.md` (Modified)
- `docs/tasks/simple-markdown-edit/task-06-docs-and-changelog.md` (Modified)
- `src/syntagmax/edit_attrs.py` (Modified)
- `src/syntagmax/edit_markers.py` (Modified)
- `src/syntagmax/extractors/markdown.py` (Modified)
- `src/syntagmax/extractors/simple_markdown.py` (Modified)
- `src/syntagmax/resources/locales/en/LC_MESSAGES/messages.mo` (Modified)
- `src/syntagmax/resources/locales/en/LC_MESSAGES/messages.po` (Modified)
- `src/syntagmax/resources/locales/ru/LC_MESSAGES/messages.mo` (Modified)
- `src/syntagmax/resources/locales/ru/LC_MESSAGES/messages.po` (Modified)
- `tests/test_cli_edit_simple_markdown.py` (Added)
- `tests/test_edit_attrs.py` (Modified)
- `tests/test_edit_markers.py` (Modified)
- `tests/test_nbsp_handling.py` (Added)
- `tests/test_simple_markdown_editing.py` (Modified)
