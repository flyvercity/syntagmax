# Deferred Items — analyze-exit-code

**Date**: 2026-11-28
**Source spec**: docs/specs/analyze-exit-code.md
**Mode**: autoflow

## Summary
`syntagmax analyze` now exits 1 when the report has errors, via `process_result`; generated CI workflows keep the report artifact on failure; docs and changelog updated. Optional recommendations and test-strength nits were left out.

## Deferred Items

| ID | Origin | Priority | Item | Rationale / Next Step |
|----|--------|----------|------|-----------------------|
| D1 | Critique 💡 P2 | Low | Reword requirement 3 for `--output console` (no summary line printed in console mode) | Behaviour unchanged; clarify wording in a later spec revision |
| D2 | Critique 🤔 P4 | Medium | Opt-out flag for existing CI users who tolerate errors | Not requested; changelog notes the breaking change. Revisit if users complain |
| D3 | Task critique 💡 | Low | Guard `bool` explicitly and note `CliRunner` `catch_exceptions` (implemented the bool guard; remaining notes not added) | Minor hardening/documentation |
| D4 | Code Review MEDIUM | Medium | `test_errors_and_warnings_as_errors_exit_1` / cleanup test never emit a real warning, so the `FatalError` path combined with errors is not exercised | Needs a fixture that yields both a report error and a logged warning |
| D5 | Code Review LOW | Low | `_run` in `tests/test_analyze_exit_code.py` leaves cwd changed by `--cwd` | Use `monkeypatch.chdir` to restore |
| D6 | Code Review LOW | Low | GitHub template `if: always()` also runs on cancellation; `!cancelled()` is an alternative | Spec mandates `always()`; revisit if desired |
| D7 | Known issue | Medium | 12 failing tests in `tests/test_change_baseline.py` and 11 ruff errors in unrelated test files exist on the base commit (environment, git not found) | Pre-existing; fix separately |

## Suggested Follow-up
D4 and D2 are candidates for the next iteration; D7 deserves its own fix.
