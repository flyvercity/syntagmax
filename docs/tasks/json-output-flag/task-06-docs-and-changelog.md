---
generated-by: "Split Tasks"
source: docs/specs/json-output-flag.md
generated-at: 2026-11-28T15:50:00+02:00
inputs-ready: false
completed: false
status: not-started
---

# Task 06: Documentation and changelog

- [ ] **Completion**
- **Source spec**: `docs/specs/json-output-flag.md`
- **Depends on**: `task-02-analyze-json.md`, `task-03-change-json.md`, `task-04-trace-json.md`, `task-05-publish-rejection.md`
- **Blocks**: `None`
- **Parallelism**: `Run sequentially: needs real output samples from tasks 02-04`

## Objective
Document the flag, JSON formats and schemas. (Task Outline 6.)

## Scope & Traceability
- **Requirements / acceptance criteria**: Req 8 (docs and example per report), 3, 4, 5, 10
- **Testing & risk strategy items**: schema/example drift
- **Out of scope**: `syntagmax schema` exposure of report schemas (deferred, critique P4).

## Implementation Guidance
- **Files to create or modify**:
  - `docs/reference/json-output.md` (new): flag semantics, supported commands, file naming, stdout/stderr rules, envelope, per-report field tables, an example per report (generated from real output), schema file locations (`src/syntagmax/resources/schemas/`), trace plugin note, `publish` rejection, exit code note.
  - `docs/reference/CLI.md` (CRLF line endings: edit byte-safely, preserve CRLF): add `--json` to the global options table and notes in `analyze`, `change report`, `trace`, `publish` sections.
  - `README.md`: one-line mention and link to `docs/reference/json-output.md` where reference docs are listed.
  - `CHANGELOG.md`: entry under `[Unreleased]` / `### Added`.
- **Established patterns to follow**: `docs/reference/` tone; `.pin/never-archive-reference-docs.md`.

## Verification Requirements
- **Automated tests**: `tests/test_json_output_docs.py` (new, small): extract the fenced `json` example blocks tagged per report from `docs/reference/json-output.md` and validate each against its schema (prevents drift).
- **Manual / integration checks**: `git diff --stat` shows CLI.md changes without whole-file CRLF churn.
- **Risk coverage**: schema/docs drift.
- **Demo command**: `uv run pytest tests/test_json_output_docs.py -q && git diff --stat docs/reference/CLI.md`
- **Expected result**: test passes; CLI.md diff limited to added lines.

## Handoff Notes
Final integration checkpoint in `summary.md`.
