# Task Summary: Non-zero Exit Code from `analyze` on Errors

- **Source spec**: `docs/specs/analyze-exit-code.md`
- **Task directory**: `docs/tasks/analyze-exit-code/`
- **Status**: `ready`

## Execution Order
1. `task-01-exit-nonzero-analyze.md` - core behaviour in `cli.py`.
2. `task-02-exit-code-tests.md` - test matrix, needs task 01.
3. `task-03-docs-and-ci-templates.md` - independent; docs and CI templates.

## Dependencies & Parallel Work
- **Sequential constraints**: 01 -> 02.
- **Safe parallel groups**: 01 with 03.
- **Shared-file / integration warnings**: none overlapping (cli.py vs cli_tools.py/docs).

## Coverage Map
| Spec requirement / acceptance criterion | Risk or testing-strategy item | Task(s) | Verification evidence |
|---|---|---|---|
| 1, 2 | errors/no errors matrix | 01, 02 | `tests/test_analyze_exit_code.py` (a), (b) |
| 3 | report written before exit | 01, 02 | (a), (f) |
| 4 | suppress-tracing | 02 | (c) |
| 5 | warnings / warnings-as-errors | 02 | (d), (e), (h) |
| 6 | other commands unchanged | 01 | existing test suite |
| 7 | docs, changelog | 03 | grep check, CHANGELOG entry |
| 8 | CI templates keep artifact | 03 | `tests/test_ci_commands.py` |
| - | cleanup on exit | 02 | (i) |

## Shared Test and Demo Setup
`uv run pytest tests`, `uv run ruff check`. Small projects built in `tmp_path` (see `tests/test_cli_log_level.py`).

## Integration Checkpoint
1. `uv run pytest tests` (no errors or warnings). 2. `uv run ruff check` (clean).

## Open Questions
- None
