---
status: applied
target: ../specs/analyze-exit-code.md, ../tasks/analyze-exit-code/
target-revision: 91da4b9
---

# Task-Level Critique Report: Non-zero Exit Code from `analyze` on Errors

- **Target Specification:** [docs/specs/analyze-exit-code.md](../specs/analyze-exit-code.md)
- **Target Tasks:** [docs/tasks/analyze-exit-code/summary.md](../tasks/analyze-exit-code/summary.md)
- **Target Revision:** `91da4b9`
- **Date:** 2026-11-28
- **Verdict:** ⚠️ **PROCEED WITH UPDATES**

---

## Executive Summary

The split tasks in [docs/tasks/analyze-exit-code/](../tasks/analyze-exit-code/summary.md) trace cleanly to all eight requirements in [docs/specs/analyze-exit-code.md](../specs/analyze-exit-code.md), preserve safe parallelisation between `task-01` (`src/syntagmax/cli.py`) and `task-03` (`src/syntagmax/cli_tools.py`, docs, and `CHANGELOG.md`), and address the Click `result_callback` mechanism verified empirically against Click (`sub_ret` passes its return value to `result_callback`, whereas `ctx.exit(1)` inside the subcommand bypasses it, and `ctx.exit(1)` inside `result_callback` propagates `SystemExit(1)` cleanly through `main()`).

Two must-address verification gaps in [task-02-exit-code-tests.md](../tasks/analyze-exit-code/task-02-exit-code-tests.md) remain before implementation:

1. **Missing `--no-git` on default `analyze` invocations in `tmp_path`:** `analyze` defaults to `metrics`, which runs `populate_revisions` (`src/syntagmax/git_utils.py`) unless `--no-git` is passed; `--allow-dirty-worktree` alone does not prevent `RepoCache.get_repo` from emitting warnings or errors on non-git `tmp_path` fixtures.
2. **Cleanup test does not require `--warnings-as-errors` on the first run:** `WarningsAsErrorsHandler` is only attached when `--warnings-as-errors` is active, so testing cleanup after a plain error run without `--warnings-as-errors` does not exercise `_cleanup_logging()`.

---

## Product Lens Findings

### 1b. User Value Assessment & Task Traceability
- **P1 (💡 Recommendation / Task Traceability — `task-02-exit-code-tests.md`):** Case (c) in [task-02-exit-code-tests.md](../tasks/analyze-exit-code/task-02-exit-code-tests.md) allows recording Requirement 4 (`--suppress-tracing`) as a limitation if a tracing-model error cannot be triggered in a small project. In `src/syntagmax/analyse.py` (`ArtifactValidator._validate_attribute_value`, `CAT_REFERENCE`, and `_validate_traces`), a `reference` attribute or `traces` rule pointing to an unknown artifact ID appends to `report.errors` when `suppress_tracing=False` and logs only a warning when `suppress_tracing=True`. Allowing a limitation fallback risks leaving Requirement 4 unverified.
  - **Suggestion:** Remove the limitation fallback in `task-02-exit-code-tests.md` and specify a minimal metamodel fixture with a `reference` attribute (or `traces` rule) pointing to an unknown target ID, asserting exit `1` without `--suppress-tracing` and exit `0` with `--suppress-tracing`.

### 1d. Edge Cases & User Experience
- All user-visible behaviours (report file and summary output before exit, `--output console`, warnings-only exit `0`, `--warnings-as-errors` exit `1`, CI artifact retention via `if: always()` / `when: always`, and `CHANGELOG.md` / `docs/reference/CLI.md` / `README.md` updates) are mapped across `task-01`, `task-02`, and `task-03`.

---

## Engineering Lens Findings

### 2a. Architecture Soundness & Implementation Readiness
- **Click callback verification:** Empirical checks with Click confirm that returning an `int` from a subcommand passes that value to `@rms.result_callback()` (`process_result`), whereas calling `ctx.exit(1)` inside the subcommand bypasses `process_result`. Calling `ctx.exit(1)` inside `process_result` in `standalone_mode=True` raises `SystemExit(1)` (a `BaseException`), which `main()` in `src/syntagmax/cli.py` propagates without hitting `except Exception:`.
- **E3 (💡 Recommendation / Type Guard — `task-01-exit-nonzero-analyze.md`):** [task-01-exit-nonzero-analyze.md](../tasks/analyze-exit-code/task-01-exit-nonzero-analyze.md) specifies `if isinstance(result, int) and result > 0: ctx.exit(1)` in `process_result`. In Python, `bool` is a subclass of `int` (`isinstance(True, int)` is `True`). Although no current `rms` subcommand returns a `bool` (verified across `src/syntagmax/cli*.py`), any future subcommand returning `True` would unexpectedly trigger exit `1`.
  - **Suggestion:** Use `isinstance(result, int) and not isinstance(result, bool) and result > 0` (or `type(result) is int and result > 0`) in `process_result`.

### 2e. Testing Strategy & Verification Readiness
- **E1 (🎯 Must-Address / Non-git Test Fixtures — `task-02-exit-code-tests.md`):** [task-02-exit-code-tests.md](../tasks/analyze-exit-code/task-02-exit-code-tests.md) invokes `CliRunner().invoke(rms, ['--cwd', ..., '-f', '.syntagmax/config.toml', 'analyze', ...])` and mentions `--allow-dirty-worktree` if needed, without `--no-git`. Unlike `tests/test_cli_log_level.py` (which invokes `analyze extract`), default `analyze` runs `metrics`, which depends on `impact` and `populate_revisions` (`src/syntagmax/main.py::process`). On a non-git `tmp_path` project, `src/syntagmax/git_utils.py::populate_revisions` calls `repos.get_repo(artifact, errors)` and logs `Could not get repo for artifact ...` warnings (or records errors), which can cause clean-project and `--warnings-as-errors` tests to fail spuriously.
  - **Suggestion:** Specify `--no-git` in the `CliRunner` invocation pattern in `task-02-exit-code-tests.md` for `tmp_path` projects.

- **E2 (🎯 Must-Address / Cleanup Verification — `task-02-exit-code-tests.md`):** Case (i) in [task-02-exit-code-tests.md](../tasks/analyze-exit-code/task-02-exit-code-tests.md) tests logging cleanup after an error run without requiring `--warnings-as-errors` on the first invocation. In `src/syntagmax/cli.py::rms` and `src/syntagmax/log_utils.py::_cleanup_logging`, `WarningsAsErrorsHandler` is only attached when `--warnings-as-errors` (or `warnings_as_errors = true`) is active. Without it, case (i) does not verify that `_cleanup_logging()` removed `WarningsAsErrorsHandler` on the non-zero exit path.
  - **Suggestion:** Update case (i) in `task-02-exit-code-tests.md` so the first invocation runs with `--warnings-as-errors` on an error project, asserts `get_warnings_handler() is None` and no `WarningsAsErrorsHandler` remains on `logging.getLogger().handlers`, and then runs a second invocation on a warning-only project without `--warnings-as-errors` expecting exit `0`.

- **E4 (💡 Recommendation / `CliRunner` Exception Handling — `task-02-exit-code-tests.md`):** In `tests/test_cli_log_level.py`, `CliRunner().invoke(rms, ...)` invokes `rms` directly rather than `main()`, so `FatalError` raised by `process_result` is captured by `CliRunner` only when `catch_exceptions=True` (the default).
  - **Suggestion:** Explicitly note in `task-02-exit-code-tests.md` that cases (e) and (h) must use default `catch_exceptions=True` (matching `tests/test_cli_log_level.py`), rather than `catch_exceptions=False`.

### 2g. Orchestration Risks
- `summary.md` correctly sequences `task-01` -> `task-02` and marks `task-01` safe in parallel with `task-03` (`src/syntagmax/cli.py` vs `src/syntagmax/cli_tools.py`, `tests/test_ci_commands.py`, `CHANGELOG.md`, `docs/reference/CLI.md`, `README.md`). Existing `tests/test_cli_log_level.py` tests run `analyze extract` on a project with zero errors and remain unaffected.

---

## Cross-Lens Insights

- **X1 (💡 Recommendation — Reliable Automated Coverage of Core Exit Matrix, P1 × E1 × E2):** Fixing `--no-git` in `tmp_path` fixtures (`E1`), exercising `WarningsAsErrorsHandler` cleanup (`E2`), and pinning the `CAT_REFERENCE` fixture for `--suppress-tracing` (`P1`) together ensure that `tests/test_analyze_exit_code.py` verifies every requirement deterministically without false failures or skipped cases.

---

## Findings Summary Table

| ID | Lens | Severity | Category | Finding | Suggestion |
|----|------|----------|----------|---------|------------|
| E1 | Engineering | 🎯 | Verification Readiness | `task-02-exit-code-tests.md` omits `--no-git` for default `analyze` (`metrics`) on non-git `tmp_path` fixtures, risking spurious `populate_revisions` warnings or errors. | Pass `--no-git` in `CliRunner` invocations in `task-02-exit-code-tests.md`. |
| E2 | Engineering | 🎯 | Verification Readiness | `task-02-exit-code-tests.md` case (i) does not require `--warnings-as-errors` on the first run, so `WarningsAsErrorsHandler` is never attached and `_cleanup_logging()` is not exercised. | Run the first invocation in case (i) with `--warnings-as-errors`, check `get_warnings_handler() is None` and root logger handlers, then run a warning-only project without `--warnings-as-errors`. |
| P1 | Product | 💡 | Task Traceability | `task-02-exit-code-tests.md` case (c) allows recording `--suppress-tracing` as a limitation despite `src/syntagmax/analyse.py` (`CAT_REFERENCE`) being trivially triggerable. | Require a `reference` attribute (or `traces` rule) fixture pointing to an unknown target ID and assert exit `1` vs `0`. |
| E3 | Engineering | 💡 | Implementation Readiness | `isinstance(result, int)` in `task-01-exit-nonzero-analyze.md` also matches `bool` (`True > 0`). | Guard with `not isinstance(result, bool)` (or `type(result) is int`). |
| E4 | Engineering | 💡 | Verification Readiness | `CliRunner().invoke(rms, ...)` on `--warnings-as-errors` cases (e) and (h) requires `catch_exceptions=True` because `rms` raises `FatalError` outside `main()`. | Note `catch_exceptions=True` in `task-02-exit-code-tests.md` for cases (e) and (h). |
| X1 | Both | 💡 | Verification × Traceability | `E1`, `E2`, and `P1` all affect deterministic verification of the exit-code matrix. | Apply `E1`, `E2`, and `P1` updates to `task-02-exit-code-tests.md` before implementation. |

---

## Verdict

⚠️ **PROCEED WITH UPDATES**

The architecture and task split are sound and ready once the two 🎯 Must-Address verification gaps (`E1`, `E2`) in [task-02-exit-code-tests.md](../tasks/analyze-exit-code/task-02-exit-code-tests.md) are resolved.


---

## Remediation Applied (Autoflow, Must-Address only)

- E1 and E2 applied to `../tasks/analyze-exit-code/task-02-exit-code-tests.md`. 💡/🤔 items (P1, E3, E4, X1) retained for human review.
