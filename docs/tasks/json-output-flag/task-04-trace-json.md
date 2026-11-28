---
generated-by: "Split Tasks"
source: docs/specs/json-output-flag.md
generated-at: 2026-11-28T15:50:00+02:00
inputs-ready: false
completed: false
status: not-started
---

# Task 04: `trace --json`

- [ ] **Completion**
- **Source spec**: `docs/specs/json-output-flag.md`
- **Depends on**: `task-01-flag-and-json-helpers.md`
- **Blocks**: `task-06-docs-and-changelog.md`
- **Parallelism**: `Safe with task-02, task-03 (cli_tools.py/trace.py owned by this task; task-05 touches cli_publish.py only)`

## Objective
JSON trace matrix output with schema; trace plugins and CSV behaviour unchanged. (Task Outline 4.)

## Scope & Traceability
- **Requirements / acceptance criteria**: Req 2, 4, 6, 8
- **Testing & risk strategy items**: matrix rows count parity with CSV; `--output console` purity; explicit output; plugins take over
- **Out of scope**: JSON passed to trace plugins.

## Implementation Guidance
- **Files to create or modify**:
  - `src/syntagmax/trace.py`: add `TraceMatrix.to_dict()`: `{'direction', 'child_type', 'parent_type', 'attribute_names', 'records': [{'record_number', 'lead_id', 'linked_id', 'attributes'}]}`. `linked_id` is a string exactly as in CSV (`"; "`-joined with `--flat`, empty when unlinked); `record_names` is not emitted (CSV does not either). Recorded as a deliberate mirror-of-CSV choice (critique P2 deferred).
  - `src/syntagmax/cli_tools.py::trace`: the command is a standalone click command with its own `-f` option; read `obj.get('json_output')`. Default name: same as today but `.json` (`trace-<from>-<to>-<date>.json`); `--delimiter` is ignored in JSON mode; `console` -> stdout; otherwise write the file and print the existing status line via `u.pprint`. The "Warning: ... not defined in the metamodel" lines already use `u.pprint` (stderr in JSON mode). When `config.trace_plugins` is set the plugin branch runs unchanged; in JSON mode print a one-line stderr note that `--json` does not apply to trace plugins.
  - `src/syntagmax/resources/schemas/trace.schema.json` (new).
- **Established patterns to follow**: `tests/test_trace.py`, `tests/test_traces.py`.
- **Constraints and non-goals**: CSV/TSV output byte-identical without `--json`.

## Verification Requirements
- **Automated tests**: `tests/test_json_output_trace.py` (new): `TraceMatrix.to_dict()` unit tests (forward, reverse, flat, attributes); validate against schema; CLI: `--json trace --child REQ --parent SYS --output console` stdout parses and `len(records)` equals the CSV row count for the same matrix; default file name ends `.json`; explicit `--output x.json` as given; `--delimiter ";"` ignored; Cyrillic ids round-trip.
- **Manual / integration checks**: with a `trace_plugins` config, JSON note on stderr and plugin runs.
- **Risk coverage**: schema drift; plugin precedence.
- **Demo command**: `uv run pytest tests/test_json_output_trace.py tests/test_trace.py tests/test_traces.py -q`
- **Expected result**: all pass.

## Handoff Notes
Task 06 documents the `linked_id` string form and the plugin note.
