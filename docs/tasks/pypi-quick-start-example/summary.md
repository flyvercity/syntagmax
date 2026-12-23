# Task Summary: Quick-Start Example for PyPI Installs (`init --example`)

- **Source spec**: `docs/specs/pypi-quick-start-example.md`
- **Task directory**: `docs/tasks/pypi-quick-start-example/`
- **Status**: `ready`

## Execution Order
1. `task-01-packaging.md` - resources must exist before the command can use them.
2. `task-02-init-example-command.md` - the feature.
3. `task-03-tests.md`, `task-04-msi-build.md`, `task-05-docs.md` - independent after their dependencies.

## Dependencies & Parallel Work
- **Sequential constraints**: 01 -> 02 -> (03, 05); 01 -> 04.
- **Safe parallel groups**: 03, 04, 05 once 02 (and 01 for 04) are done.
- **Shared-file / integration warnings**: `pyproject.toml` is edited by tasks 01 and 04; `src/syntagmax/init_cmd.py` by tasks 01 and 02. Do not run these pairs concurrently.

## Coverage Map
| Spec requirement / acceptance criterion | Risk or testing-strategy item | Task(s) | Verification evidence |
|---|---|---|---|
| 1 writes demo | CLI/unit | 02, 03 | test case 1; demo command |
| 2 works from wheel | clean-environment end to end | 01, 03 | test cases 10, 11 |
| 3 refuse non-empty | data loss | 02, 03 | test cases 2, 3 |
| 4 commands exit 0 | integration | 03, 05 | test case 9; README run |
| 5 content and exclusions | packaging | 01, 03 | test cases 1, 10 |
| 6 init unchanged | regression | 02, 03 | existing init tests |
| 7 help text | CLI | 02 | `syntagmax init --help` shows `--example` |
| 8 README | docs drift | 05 | README run |
| 9 CHANGELOG | docs | 05 | entry present |
| packaging unit checks | resolver | 01 | `tests/test_example_packaging.py` |
| MSI risk | frozen build | 04 | config check |
| missing resource, partial copy, permissions | edge cases | 02, 03 | test cases 5, 6, 7 |

## Shared Test and Demo Setup
- Python commands run through `uv run`. Temp directories under `$env:TEMP`. Git commits in tests use `-c user.name=t -c user.email=t@t`.

## Integration Checkpoint
1. `uv run ruff check src tests; uv run ruff format --check src tests`
2. `uv run pytest -q`
3. `uv build` and the task 01 archive check
4. README sequence from task 05 in an empty directory

## Open Questions
- None blocking. Decision Q5 (no `outputs/report.md`) is flagged in the spec for author confirmation.