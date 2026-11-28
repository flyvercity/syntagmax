---
generated-by: "Plan Spec"
source: docs/seed/analyze-exit-code.md
generated-at: 2026-11-28T13:30:00Z
status: draft
critiqued-revision:
---

# Spec: Non-zero Exit Code from `analyze` on Errors

## Problem Statement
`syntagmax analyze` writes its report and returns normally, so the process exits 0 even when the report contains errors. CI pipelines (including those installed by `ci install analyze`) cannot gate on analysis results.

## Requirements
1. When `analyze` completes and `report.errors` is non-empty, the process exits with code 1.
2. When `report.errors` is empty, the exit code remains 0.
3. The report file (or console output) and the summary line are produced before the process exits.
4. Errors suppressed by `--suppress-tracing` are not in `report.errors` and do not affect the exit code.
5. Warnings do not affect the exit code unless `--warnings-as-errors` is given or configured, in which case the existing behaviour applies (fatal error, exit 1).
6. Other commands (`trace`, `change`, `publish`, `edit`, ...) are unchanged.
7. `CHANGELOG.md` records the behaviour change; README/reference docs and generated CI snippets are checked for assumptions that `analyze` always exits 0.

## Background
- `cli.py::analyze` calls `process(step, config)`, renders the report, writes it, prints a summary with `error_count`, and returns.
- `main()` maps `FatalError` to exit 1, `RMSException` to 2, other exceptions to 3.
- `process_result` (the group result callback) raises `FatalError` when warnings were collected and `--warnings-as-errors` is active.
- `ci install analyze` (`cli_tools.py`) writes GitHub/GitLab workflows that run `syntagmax analyze`.

## Proposed Solution
After report output and the summary, if `error_count > 0` the command exits with status 1. Exit is done via the click-idiomatic mechanism (`ctx.exit(1)`/`SystemExit(1)`), not by raising `FatalError`, to avoid the extra "fatal error" message and to keep the result callback running.

```mermaid
flowchart TD
    A[analyze] --> B[process step]
    B --> C[render + write report]
    C --> D[print summary]
    D --> E{report.errors?}
    E -- yes --> F[exit 1]
    E -- no --> G[exit 0]
    G --> H[process_result: warnings-as-errors check]
```

Open design point: the result callback (`process_result`) must still run when exiting non-zero so the log handler is cleaned up. The task must verify this with click's `CliRunner`.

## Testing & Risk Strategy
- CLI-level tests (`CliRunner`) on a small project: errors present → exit 1 and report written; no errors → exit 0; errors only suppressed by `--suppress-tracing` → exit 0.
- Warning-only project: exit 0; with `--warnings-as-errors` → exit 1.
- `--output console` with errors: output printed, exit 1.
- Risk: existing CI users break. Mitigation: changelog entry, documentation.
- Risk: cleanup skipped on early exit. Mitigation: test that logging handlers are cleaned (second invocation in the same process behaves normally).
- Run `pytest tests`; no errors or warnings.

## Task Outline
1. Exit non-zero from `analyze` after output when errors exist.
2. Tests for exit-code matrix (errors, none, suppressed, warnings, `--warnings-as-errors`, console output).
3. Documentation: changelog entry, README/reference check, CI snippet check.

## Resolved Decisions
- Exit code 1: Q1 `default-applied`.
- Suppressed tracing errors never count: Q2 `default-applied`.
- Report written before exit: Q3 `default-applied`.
- `analyze` only: Q4 `default-applied`.
- Changelog entry and docs check: Q5 `default-applied`.
- Warnings affect exit only with `--warnings-as-errors`: from seed feedback (Gate Input, question 4).
