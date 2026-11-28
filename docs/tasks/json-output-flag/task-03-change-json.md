---
generated-by: "Split Tasks"
source: docs/specs/json-output-flag.md
generated-at: 2026-11-28T15:50:00+02:00
inputs-ready: false
completed: false
status: not-started
---

# Task 03: `change report --json` (full, `--summary`, `--single`)

- [ ] **Completion**
- **Source spec**: `docs/specs/json-output-flag.md`
- **Depends on**: `task-01-flag-and-json-helpers.md`
- **Blocks**: `task-06-docs-and-changelog.md`
- **Parallelism**: `Safe with task-02, task-04 (cli_change.py/change_render.py are owned only by this task)`

## Objective
JSON change reports with a top-level `records` array, schema, and the console / single / no-changes contracts from requirement 5a. (Task Outline 3.)

## Scope & Traceability
- **Requirements / acceptance criteria**: Req 2, 4, 5a, 6, 7, 8
- **Testing & risk strategy items**: `change report --json` multi-record console, no-changes, per-record file output; `--summary`; `--single`; images by path; schema validation
- **Out of scope**: `change baseline` (no report; ignores `--json`).

## Implementation Guidance
- **Files to create or modify**:
  - `src/syntagmax/change_render.py`: add `change_record_to_dict(data: ChangeReportData, summary: bool) -> dict` beside the renderers, built from the dataclasses (not Markdown): `record_name`, `summary` counts (`compute_summary`), `file_diffs` (`path`, `status` via `FileStatus` value, `old_path`), `artifacts` (`added`, `removed`: `{id, type, file_path, fields}`; `modified`: `{id, type, file_path, changed_fields: {name: {before, after}}, content_changed, before_text, after_text}`), `text_fragments` (when `text_diff`), `binary_artifacts` (`id`, `type`, `file_path`, `binary_changed`, `hash_base`, `hash_target`, image properties, `field_changes`; images referenced by path only), `extraction_errors` (`file_path`, `error_message`, `fallback_diff`). With `summary=True`, omit content (`before_text`, `after_text`, field values, `fallback_diff`), as the Markdown summary does; keep ids/types/paths. Add `change_document(records, base_revision, target_revision, generated_at, summary)` wrapping `jo.envelope('change', ...)` with `records`.
  - `src/syntagmax/cli_change.py::change_report`: in JSON mode collect per-record dicts alongside `reports`. No-changes branch: in JSON mode emit a document with `records: []` (to console, to the explicit `--single` file path, or into the default/explicit output directory using the consolidated name) and keep the warning on stderr via `u.pprint`, then return. Output: `console` -> one document with all records (no `--- name ---` separators); `--single` -> one document, file name `change-<base>-to-<target>-<date>[-summary].json` in a directory output or the explicit path as given; otherwise one `.json` file per record in the `--output` directory (document with a single-element `records`), named like the Markdown file with `.json`.
  - `src/syntagmax/resources/schemas/change.schema.json` (new).
- **Data/API/UI behaviour**: `base_revision`/`target_revision` are the CLI strings as today; `generated_at` is passed through unchanged (ISO-8601 reformatting and resolved hashes are deferred, recorded in the critique as P3).
- **Established patterns to follow**: tests in `tests/test_change_report.py` / `tests/test_change_summary.py` (git fixtures); note `tests/test_change_baseline.py` fails in this environment (git binary) - pre-existing, unrelated.
- **Constraints and non-goals**: Markdown path untouched; no new git behaviour.

## Verification Requirements
- **Automated tests**: `tests/test_json_output_change.py` (new): unit-level `change_record_to_dict` on hand-built `ChangeReportData` (added/removed/modified/binary/extraction error; summary omits content; Enum and tuple fields serialise); validate against schema. CLI-level (if the git fixtures work in this environment; otherwise unit-level plus CLI via monkeypatched helpers, record the limitation): multi-record `--output console` parses as one document; `--base X --target X` yields `records == []` on stdout with warning on stderr; `--single`; per-record files in the `--output` directory; `--summary`.
- **Manual / integration checks**: run against this repository's own history if a project config exists, otherwise a temp git repo.
- **Risk coverage**: stdout purity for multi-record console and no-changes; contract consistency of `--output` (file vs directory).
- **Demo command**: `uv run pytest tests/test_json_output_change.py tests/test_change_report.py tests/test_change_summary.py -q`
- **Expected result**: new tests pass; existing change tests unchanged.

## Handoff Notes
Do not rename existing renderer functions. Task 06 documents the `records` structure.
