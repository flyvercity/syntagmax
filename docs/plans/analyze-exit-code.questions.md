---
generated-by: "Plan Spec"
spec: docs/specs/analyze-exit-code.md
generated-at: 2026-11-28T13:00:00Z
status: resolved
round: 1
---

# Plan Questionnaire: Non-zero Exit Code from `analyze` on Errors

- **Seed(s)**: `docs/seed/analyze-exit-code.md`
- **Refining notes**: None

Grounding: `analyze` (`cli.py`) collects `report.errors`, writes the report, prints a summary and returns normally (exit 0). `main()` maps `FatalError` to exit 1, `RMSException` to 2, other exceptions to 3. `--warnings-as-errors` is already handled in `process_result` by raising `FatalError(warnings)` (exit 1).

## Round 1 — 2026-11-28

### Q1: Which exit code for "report contains errors"?
- **Why it matters**: Fixes the CLI contract for CI users and tests. 1 is already used for fatal errors, so reusing it makes "errors found" and "fatal error" indistinguishable.
- **Recommended default**: Exit code 1, same as other failures (simple, matches CI convention). Fatal/crash codes (1/2/3) stay as they are.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q1 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q1 -->

### Q2: Does `--suppress-tracing` still affect the exit code?
- **Why it matters**: Suppressed tracing errors are not added to `report.errors`, so they would not fail the run. This confirms that is intended.
- **Recommended default**: Yes. Only errors present in the report count; suppressed ones never do.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q2 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q2 -->

### Q3: Should the report still be written when exiting non-zero?
- **Why it matters**: Users need the report to see what failed. The exit must happen after output, not before.
- **Recommended default**: Yes. Write/print the report and summary first, then exit non-zero.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q3 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q3 -->

### Q4: Scope: only `analyze`, or other report commands too?
- **Why it matters**: `trace`, `change` and `publish` also produce reports. The seed names only `analyze`.
- **Recommended default**: `analyze` only. Other commands are out of scope.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q4 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q4 -->

### Q5: Is this a breaking change needing a changelog/release note?
- **Why it matters**: Existing CI pipelines (including those from `ci install analyze`) will start failing on projects with errors.
- **Recommended default**: Yes. Add a `CHANGELOG.md` entry flagging the behaviour change, and update README and the generated CI snippets only if they assume exit 0.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q5 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q5 -->

## Assumptions (applied if questions are left at their defaults)
- Q1: exit code 1 when `report.errors` is non-empty.
- Q2: suppressed tracing errors never affect the exit code.
- Q3: report output and summary happen before the non-zero exit.
- Q4: only `analyze` changes.
- Q5: changelog entry added; README/CI snippets reviewed for exit-0 assumptions.
