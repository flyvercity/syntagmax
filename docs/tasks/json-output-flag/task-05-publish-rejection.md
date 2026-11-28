---
generated-by: "Split Tasks"
source: docs/specs/json-output-flag.md
generated-at: 2026-11-28T15:50:00+02:00
inputs-ready: false
completed: false
status: not-started
---

# Task 05: `publish --json` rejection and flag-ignoring commands

- [ ] **Completion**
- **Source spec**: `docs/specs/json-output-flag.md`
- **Depends on**: `task-01-flag-and-json-helpers.md`
- **Blocks**: `task-06-docs-and-changelog.md`
- **Parallelism**: `Safe with task-02, task-03, task-04 (only cli_publish.py plus a new test file)`

## Objective
`publish` fails clearly with `--json`; `init`, `edit`, `ci`, `ai`, `mcp`, `schema`, `change baseline` ignore it. (Task Outline 5.)

## Scope & Traceability
- **Requirements / acceptance criteria**: Req 3
- **Testing & risk strategy items**: `publish --json` errors clearly; non-report commands ignore the flag
- **Out of scope**: new publish behaviour.

## Implementation Guidance
- **Files to create or modify**:
  - `src/syntagmax/cli_publish.py::publish`: at function entry (before argument and config validation) `if obj.get('json_output'): raise FatalError(...)` (as in the spec; `FatalError` takes `list[str] | str`; `main()` prints "1 fatal error(s): ..." and exits 1; `FatalError` is raised from the command, so it propagates as `result.exception` under `CliRunner.invoke`, with empty `result.output`). The message must say `--json` is not supported for `publish` and that the published document is Markdown.
- **Established patterns to follow**: `tests/test_cli_publish.py`.

## Verification Requirements
- **Automated tests**: `tests/test_json_output_publish.py` (new): `--json publish --all` outside a project (no config) fails with a `FatalError` whose message mentions `--json` (assert on `result.exception`, not `result.output`, following `tests/test_cli_publish.py`), not the config error; with a valid project fails with non-zero exit and message; `--json init` (tmp dir), `--json schema config` (stdout still a valid JSON schema, unaffected), `--json change baseline --dry-run` (skip if git unavailable) are not affected by the flag.
- **Manual / integration checks**: none beyond tests.
- **Risk coverage**: ordering of `publish` validation (critique E5).
- **Demo command**: `uv run pytest tests/test_json_output_publish.py tests/test_cli_publish.py -q`
- **Expected result**: all pass.

## Handoff Notes
Task 06 lists these behaviours in docs.
