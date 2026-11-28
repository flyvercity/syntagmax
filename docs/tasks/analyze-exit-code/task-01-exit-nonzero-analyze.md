---
generated-by: "Split Tasks"
source: docs/specs/analyze-exit-code.md
generated-at: 2026-11-28T14:00:00+00:00
inputs-ready: false
completed: false
status: not-started
---

# Task 01: Exit non-zero from `analyze` via the result callback

- [ ] **Completion**
- **Source spec**: `docs/specs/analyze-exit-code.md`
- **Depends on**: `None`
- **Blocks**: `task-02-exit-code-tests.md`
- **Parallelism**: `Safe with task-03-docs-and-ci-templates.md` (different files)

## Objective
After `analyze` writes its report and summary, the process exits 1 when `report.errors` is non-empty, 0 otherwise; logging cleanup still runs.

## Scope & Traceability
- **Requirements / acceptance criteria**: 1, 2, 3, 4, 5, 6
- **Testing & risk strategy items**: cleanup-on-exit risk, proposed solution rationale (E1)
- **Out of scope**: tests (task 02), docs/CI templates (task 03).

## Implementation Guidance
- **Files to create or modify**: `src/syntagmax/cli.py`: make `analyze` return `error_count` (an `int`) at the end (after summary printing); in `process_result`, after `_cleanup_logging()` and the existing warnings-as-errors `FatalError` check, add `if isinstance(result, int) and result > 0: ctx.exit(1)`. Do not call `ctx.exit` inside `analyze`.
- **Data/API/UI behaviour**: other commands return `None`, so `result` is `None` and nothing changes. Confirm click passes the subcommand return value to the result callback (verify empirically; if not, fall back to storing the count in `ctx.meta`/`ctx.obj` and reading it in `process_result`).
- **Established patterns to follow**: existing `process_result` structure in `src/syntagmax/cli.py`.
- **Constraints and non-goals**: no new CLI options; do not raise `FatalError` for report errors (avoids the extra "fatal error" message).

## Verification Requirements
- **Automated tests**: covered by task 02; run existing `uv run pytest tests` for regressions (tests that invoke `analyze` on projects with errors may now see exit 1: update only if they assert exit 0 on error projects).
- **Manual / integration checks**: run `analyze` on a project with errors and check `echo $?` is 1; report file exists.
- **Risk coverage**: cleanup skipped on early exit.
- **Demo command**: `uv run pytest tests/test_cli_log_level.py -q`
- **Expected result**: passes; existing tests still green.

## Handoff Notes
Task 02 relies on `analyze` returning the error count and `process_result` exiting 1.
