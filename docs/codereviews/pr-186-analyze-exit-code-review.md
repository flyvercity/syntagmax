# PR Review: #186 — Non-zero Exit Code from `analyze` on Errors

**Reviewed**: 2026-11-28
**Branch**: local `HEAD` vs `081a1a8` (PR #186)
**Decision**: APPROVE with comments

## QA & Verification Guidance
- **Risk Assessment & Migration Notes**: Breaking behavioural change for CI pipelines that previously ignored analysis errors because `syntagmax analyze` always exited `0`. Existing CI workflows using `ci install analyze` should be regenerated (or updated) to add `if: always()` (GitHub Actions) or `when: always` (GitLab CI) so `report.md` is still uploaded when `analyze` exits `1`. No database or config migrations required.
- **Behavioral Changes to Verify**:
  - `syntagmax analyze` exits `1` when `report.errors` is non-empty, after writing the report file (or printing to `--output console`) and printing the summary line.
  - `syntagmax analyze` exits `0` when `report.errors` is empty, or when all errors are suppressed by `--suppress-tracing`.
  - Warnings alone exit `0`; with `--warnings-as-errors`, warnings exit `1` via `FatalError` after logging cleanup.
  - Other subcommands (`init`, `trace`, `change`, `publish`, `edit`, `ci`, `mcp`, `schema`) remain unchanged.
  - `syntagmax ci install analyze` emits `if: always()` on the GitHub `Upload Report Artifact` step and `when: always` under GitLab `artifacts:`.
- **Testing Hints for QA**:
  1. Run `syntagmax analyze` on a project with a metamodel/tracing error: confirm `.syntagmax/outputs/report.md` is written, the summary line reports the error count, and `echo $?` is `1`.
  2. Re-run with `--suppress-tracing` on a tracing-only error project: confirm exit code is `0`, and with `--warnings-as-errors --suppress-tracing` confirm exit code is `1`.
  3. Run `syntagmax ci --target github install analyze` and `syntagmax ci --target gitlab install analyze` and verify both generated files retain `.syntagmax/outputs/report.md` upload on failure.

## Technical Summary
`analyze` returns `error_count` (`int`) to Click's group `result_callback` (`process_result` in `src/syntagmax/cli.py`), which runs `_cleanup_logging()`, checks `--warnings-as-errors`, and then exits with `ctx.exit(1)` when `isinstance(result, int) and not isinstance(result, bool) and result > 0`. Routing the exit through `process_result` ensures logging cleanup executes on both normal and error-exit paths, and `main()` propagates `SystemExit(1)` cleanly without extra error banners or tracebacks.

## Findings

### CRITICAL
None

### HIGH
None

### MEDIUM
- **Combined errors + `--warnings-as-errors` test does not emit any warnings** (`tests/test_analyze_exit_code.py`, `test_errors_and_warnings_as_errors_exit_1` and `test_cleanup_runs_after_error_exit`):
  Both tests invoke `_make_project(tmp_path, ref='NOPE-9')` with `--warnings-as-errors` (without `--suppress-tracing`). Running that fixture with `--no-git` produces `1` report error and `0` `WARNING` log records, so `warnings` in `process_result` (`src/syntagmax/cli.py`) is `[]` and `FatalError(warnings)` is never raised. As a result, `test_errors_and_warnings_as_errors_exit_1` only exercises the `ctx.exit(1)` branch rather than the combined `FatalError` precedence path described in `docs/specs/analyze-exit-code.md`, and `test_cleanup_runs_after_error_exit` cleans up an empty `WarningsAsErrorsHandler`. Triggering a real warning alongside the report error would cover both behaviours.

### LOW
- **Process-wide CWD mutation in CLI tests** (`tests/test_analyze_exit_code.py`, `_run`):
  `_run` passes `--cwd str(project)`, which triggers `os.chdir(ctx.obj['cwd'])` in `src/syntagmax/cli.py` without restoring the previous working directory afterwards (e.g., via `monkeypatch.chdir`). Any subsequent test in the same pytest process that depends on the original CWD is exposed to side effects.
- **GitHub Actions `if: always()` runs upload on cancellation/setup failure** (`src/syntagmax/cli_tools.py`, `ci_install_analyze`):
  `if: always()` matches `docs/specs/analyze-exit-code.md` Requirement 8 verbatim and is valid YAML, though it also runs the upload step if the workflow is cancelled or fails during checkout/installation (`actions/upload-artifact@v7` defaults to warning rather than failing when the path is absent). Using `if: ${{ !cancelled() }}` would avoid running on cancellation if desired.

## Validation Results

| Check | Result |
|---|---|
| Type check | Skipped (no type checker configured in `pyproject.toml`) |
| Lint (`uv run ruff check`) | Pass on all changed files (`src/syntagmax/cli.py`, `src/syntagmax/cli_tools.py`, `tests/test_analyze_exit_code.py`, `tests/test_ci_commands.py`); 11 pre-existing errors in unrelated test files |
| Tests (`uv run pytest tests -q`) | 1200 passed, 12 pre-existing failures in `tests/test_change_baseline.py` (git committer identity unset in environment); 14/14 passed in `tests/test_analyze_exit_code.py` and `tests/test_ci_commands.py` |
| Build | Skipped |

## Files Reviewed
- `src/syntagmax/cli.py` — Modified (`process_result` exits `1` on positive `int` result; `analyze` returns `error_count`)
- `src/syntagmax/cli_tools.py` — Modified (`if: always()` and `when: always` in `ci_install_analyze`)
- `tests/test_analyze_exit_code.py` — Added (exit-code matrix tests for `analyze`)
- `tests/test_ci_commands.py` — Modified (assertions for `if: always()` and `when: always`)
- `CHANGELOG.md` — Modified (`[Unreleased]` entry for `analyze` exit code and CI templates)
- `README.md` — Modified (exit code `1` note under `Running Analysis`)
- `docs/reference/CLI.md` — Modified (`Exit status`, `ci install analyze`, and `Exit Codes` table updated)
