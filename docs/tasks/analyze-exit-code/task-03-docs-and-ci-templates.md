---
generated-by: "Split Tasks"
source: docs/specs/analyze-exit-code.md
generated-at: 2026-11-28T14:00:00+00:00
inputs-ready: false
completed: false
status: not-started
---

# Task 03: Documentation and CI templates

- [ ] **Completion**
- **Source spec**: `docs/specs/analyze-exit-code.md`
- **Depends on**: `None`
- **Blocks**: `None`
- **Parallelism**: `Safe with task-01-exit-nonzero-analyze.md` (different files)

## Objective
Changelog, exit-code docs, and CI templates that keep the report artifact on failure.

## Scope & Traceability
- **Requirements / acceptance criteria**: 7, 8
- **Testing & risk strategy items**: `ci install analyze` test; existing-CI-users risk mitigation.
- **Out of scope**: version bump of `pyproject.toml` (release process handles CalVer).

## Implementation Guidance
- **Files to create or modify**:
  - `src/syntagmax/cli_tools.py::ci_install_analyze`: add `if: always()` to the GitHub `Upload Report Artifact` step; add `when: always` under GitLab `artifacts:`.
  - `tests/test_ci_commands.py`: extend the analyze github/gitlab tests to assert `if: always()` and `when: always`.
  - `CHANGELOG.md`: add an `## [Unreleased]` section (above the latest release) with a `### Changed` entry: `syntagmax analyze` now exits with code 1 when the report contains errors; generated CI workflows keep the report artifact on failure.
  - `docs/reference/CLI.md`: in the `## Exit Codes` section note that `analyze` exits 1 when the report contains errors (or warnings with `--warnings-as-errors`); in the `analyze` section mention it too.
  - `README.md`: check for any exit-0 assumption; add a brief note only if analyze behaviour is described there.
- **Established patterns to follow**: Keep a Changelog format already used in `CHANGELOG.md`.
- **Constraints and non-goals**: do not touch `ci install publish`.

## Verification Requirements
- **Automated tests**: `tests/test_ci_commands.py` assertions above.
- **Manual / integration checks**: `grep -n "exit" docs/reference/CLI.md README.md` shows consistent statements.
- **Risk coverage**: existing CI users break (changelog/docs); report lost on failure (templates).
- **Demo command**: `uv run pytest tests/test_ci_commands.py -q`
- **Expected result**: all pass.

## Handoff Notes
None.
