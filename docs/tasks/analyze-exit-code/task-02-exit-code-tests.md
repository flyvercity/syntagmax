---
generated-by: "Split Tasks"
source: docs/specs/analyze-exit-code.md
generated-at: 2026-11-28T14:00:00+00:00
inputs-ready: false
completed: false
status: not-started
---

# Task 02: Exit-code test matrix

- [ ] **Completion**
- **Source spec**: `docs/specs/analyze-exit-code.md`
- **Depends on**: `task-01-exit-nonzero-analyze.md`
- **Blocks**: `None`
- **Parallelism**: `Run sequentially because it asserts task 01 behaviour`

## Objective
CLI-level tests for the full exit-code matrix.

## Scope & Traceability
- **Requirements / acceptance criteria**: 1-6
- **Testing & risk strategy items**: all CLI-level bullets, cleanup test, non-default step, combined errors + warnings-as-errors
- **Out of scope**: CI template tests (task 03).

## Implementation Guidance
- **Files to create or modify**: `tests/test_analyze_exit_code.py` (new, with SPDX header like `tests/test_cli_log_level.py`): helper building a small project in `tmp_path` (mirror `_make_project`/`_isolated_env` in `tests/test_cli_log_level.py`); one variant that produces `report.errors` (e.g. an artifact violating the metamodel, such as a REQ missing a mandatory attribute; determine a reliable trigger by experimenting), one clean variant, and one warning-only variant (`has_metamodel=False` style).
- **Established patterns to follow**: `CliRunner().invoke(rms, ['--cwd', ..., '-f', '.syntagmax/config.toml', 'analyze', ...], env=...)`.
- **Constraints and non-goals**: no network. Default `analyze` (`metrics`) calls `populate_revisions` (`src/syntagmax/git_utils.py`), which can record errors/warnings on non-git `tmp_path` fixtures; either pass the `--no-git` global option or `git init` the fixture, so that exit codes reflect only the scenario under test (critique E1, task-level).

## Verification Requirements
- **Automated tests**: cases: (a) errors -> exit 1, report file exists, 'error(s) found' in output; (b) no errors -> exit 0; (c) errors only suppressed by `--suppress-tracing` -> exit 0 (use a tracing-model error if one can be triggered; otherwise record as limitation); (d) warnings only -> exit 0; (e) warnings with `--warnings-as-errors` -> exit 1; (f) `--output console` with errors -> markdown printed, exit 1; (g) `analyze tree` with errors -> exit 1; (h) errors + `--warnings-as-errors` warnings -> exit 1; (i) cleanup: the first invocation is an error run with `--warnings-as-errors` (so a `WarningsAsErrorsHandler` is attached), then assert the root logger handler set is unchanged after it and that a second clean invocation in the same process exits 0 with no carried-over warnings (critique E2, task-level).
- **Manual / integration checks**: none.
- **Risk coverage**: cleanup skipped on early exit; CI users break (behaviour pinned).
- **Demo command**: `uv run pytest tests/test_analyze_exit_code.py -q`
- **Expected result**: all pass, no warnings.

## Handoff Notes
If a case (e.g. tracing-suppression) cannot be triggered with a small project, document the gap in the test module and in the task completion notes.
