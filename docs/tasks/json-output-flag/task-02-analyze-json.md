---
generated-by: "Split Tasks"
source: docs/specs/json-output-flag.md
generated-at: 2026-11-28T15:50:00+02:00
inputs-ready: false
completed: false
status: not-started
---

# Task 02: `analyze --json`

- [ ] **Completion**
- **Source spec**: `docs/specs/json-output-flag.md`
- **Depends on**: `task-01-flag-and-json-helpers.md`
- **Blocks**: `task-06-docs-and-changelog.md`
- **Parallelism**: `Safe with task-03, task-04 (different files); shared test helper from task 01 only`

## Objective
Produce a JSON analyze report with a shipped JSON Schema, preserving exit-code behaviour. (Task Outline 2.)

## Scope & Traceability
- **Requirements / acceptance criteria**: Req 2, 4, 6, 8, 9
- **Testing & risk strategy items**: per-command validation against schema; stdout purity with `--output console`; `--lang ru`; Cyrillic round trip; schema drift
- **Out of scope**: change/trace.

## Implementation Guidance
- **Files to create or modify**:
  - `src/syntagmax/report.py`: add `Report.to_dict()` returning `{'error_count', 'errors': [{message, category, input_record, artifact_id, artifact_type, file_path, line_range}], 'metrics', 'metrics_by_input': [{'input', 'metrics'}], 'impact', 'tasks_summary', 'tree_text'}` (nullable where the dataclass field is `None`); errors go through `ReportError.from_any`; `line_range` as `[start, end]` or null. `category` is the raw category code (not localized); `message` is as produced (localized per `--lang`).
  - `src/syntagmax/cli.py::analyze`: default output `config.output_dir() / ('report.json' if json else 'report.md')`; when JSON, `jo.emit(jo.envelope('analyze', **report.to_dict()), output)` instead of `report.render()`. Keep `return error_count`; keep the status line via `u.pprint` (stderr in JSON mode) only for non-console output.
  - `src/syntagmax/resources/schemas/analyze.schema.json` (new): JSON Schema (draft 2020-12) for the document above, `schema_version` const 1, `command` const `analyze`.
- **Established patterns to follow**: `tests/test_analyze_exit_code.py` project builder and `_run` helper.
- **Constraints and non-goals**: `process_result` untouched; `ctx.exit(1)` still fires after the report is emitted.

## Verification Requirements
- **Automated tests**: `tests/test_json_output_analyze.py` (new): (a) project with a reference error: `--json analyze` exits 1, `.syntagmax/outputs/report.json` exists and validates against the schema, `error_count == 1`; (b) clean project: exit 0, `errors == []`; (c) `--json analyze --output console`: `json.loads(result.stdout)` succeeds and validates, with a `lg` warning present only in stderr; (d) explicit `--output out/r.json` used as given; (e) `--lang ru` localizes `message` but keys unchanged; Cyrillic content survives `ensure_ascii=False`; (f) `--suppress-tracing` still exits 0; (g) `--json --warnings-as-errors` with warnings behaves like the Markdown path; (h) without `--json` `report.md` is produced and no `report.json`.
- **Manual / integration checks**: compare `error_count` with the "N error(s) found" status message.
- **Risk coverage**: schema drift; exit code independence (Req 9).
- **Demo command**: `uv run pytest tests/test_json_output_analyze.py tests/test_analyze_exit_code.py -q`
- **Expected result**: all pass.

## Handoff Notes
Schema files are loaded with `jo.load_schema('analyze')`. Task 06 documents the schema and an example copied from a real run.
