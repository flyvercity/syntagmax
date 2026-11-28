# Task Summary: Simple Markdown Edit Parity and NBSP Warning

- **Source spec**: `docs/specs/simple-markdown-edit.md`
- **Task directory**: `docs/tasks/simple-markdown-edit/`
- **Status**: `ready`

## Execution Order
1. `task-01-nbsp-markdown-split.md` - adds the shared warning msgid and the markdown-driver split.
2. `task-02-nbsp-simple-markdown.md` - reuses the msgid; touches `simple_markdown.py`.
3. `task-03-simple-markdown-extractor-edit-fixes.md` - CRLF/BOM fixes in the same file (after 02).
4. `task-04-edit-gate-and-markers-notice.md` - command gate and `edit markers` notice.
5. `task-05-cli-tests-simple-markdown.md` - end-to-end CLI tests.
6. `task-06-docs-and-changelog.md` - documentation and changelog.

## Dependencies & Parallel Work
- **Sequential constraints**: 01 -> 02 -> 03 -> 04 -> 05 -> 06.
- **Safe parallel groups**: {01, 04} (disjoint files); everything else is sequential because of shared files.
- **Shared-file / integration warnings**: `simple_markdown.py` is edited by 02 and 03; `.po`/`.mo` by 01 only; `tests/test_nbsp_handling.py` created by 01 and extended by 02. Tasks 1-2 and 3-4 are independent streams (separate commits allow independent revert).

## Coverage Map
| Spec requirement / acceptance criterion | Risk or testing-strategy item | Task(s) | Verification evidence |
|---|---|---|---|
| Req 1 `edit attrs` on simple-markdown | CLI add/del/replace/csv/dry-run | 04, 05 | `tests/test_cli_edit_simple_markdown.py` |
| Req 2 `--type field` rejected | `--type field` error | 04, 05 | tests in `test_edit_attrs.py`, CLI test |
| Req 3 `edit identification` | identification via CLI | 05 | CLI test |
| Req 4 `edit markers` notice | notice | 04, 05 | `test_edit_markers.py`, CLI test |
| Req 5 formatting, CRLF, BOM | formatting preservation | 03, 05 | `test_simple_markdown_editing.py` |
| Req 6 no renames, `id` inserted | filename-derived IDs | 03, 05 | CLI test |
| Req 7 dry-run | dry-run | 04, 05 | CLI test |
| Req 8 NBSP in attributes errors | NBSP matrix | 01, 02 | `tests/test_nbsp_handling.py` |
| Req 9 NBSP in contents warns; ops succeed | matrix, `--warnings-as-errors`, interplay | 01, 02, 05 | tests |
| Req 10 localized (en, ru) | localization | 01, 02 | ru test; compiled `.mo` |
| Req 11 pre-parse NBSP check | YAML-syntax NBSP | 02 | `tests/test_nbsp_handling.py` |
| Docs (README, reference, changelog) | discoverability | 06 | grep check |

## Shared Test and Demo Setup
`uv run pytest tests -q` (baseline: 12 failures in `tests/test_change_baseline.py`, environment git issue, 1241 passed) and `uv run ruff check` (baseline: 11 errors in unrelated files). CLI tests use `click.testing.CliRunner` with `SYNTAGMAX_HOME` isolated, as in `tests/test_cli_log_level.py`.

## Integration Checkpoint
1. `uv run pytest tests/test_nbsp_handling.py tests/test_simple_markdown_editing.py tests/test_cli_edit_simple_markdown.py tests/test_edit_attrs.py tests/test_edit_markers.py tests/test_i18n.py -q`
2. `uv run pytest tests -q` - only baseline failures.
3. `uv run ruff check` - no new errors.

## Open Questions
- None blocking. Deferred to human review (critique): P3 (whether `id` is materialised for schema-matching filename IDs), P4 (`edit markers --all` notice policy; task 04 assumes notices only for non-obsidian sections with markers configured), E3 (reserved keys, no-frontmatter `del`), E4 (write-then-fail under `--warnings-as-errors`).
