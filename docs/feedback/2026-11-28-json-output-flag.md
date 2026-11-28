# Deferred Items — json-output-flag

**Date**: 2026-11-28
**Source spec**: docs/specs/json-output-flag.md
**Mode**: autoflow

## Summary
The global `--json` flag shipped for `analyze`, `change report` (full, `--summary`, `--single`) and `trace`, with shipped JSON Schemas, reference docs, and `publish --json` rejection. Data-contract refinements and a few test/packaging items were intentionally left out.

## Deferred Items

| ID | Origin | Priority | Item | Rationale / Next Step |
|----|--------|----------|------|-----------------------|
| D1 | Critique 💡 P2 (docs/critiques/json-output-flag.critique.md) | Medium | `trace` JSON mirrors the CSV: `linked_id` is a `"; "`-joined string with `--flat` and `record_names` is not emitted | A list-valued `linked_id` and the artifact-to-record map would be friendlier to programs; needs a `schema_version` 2 or an additive key. |
| D2 | Critique 🤔 P3 | Medium | `change` JSON passes `generated_at` through unchanged (`YYYY-MM-DD HH:MM UTC`) and carries the CLI revision strings only | Add an ISO-8601 timestamp and the resolved `base_hash`/`target_hash` as additive keys. |
| D3 | Critique 🤔 P4 | Low | `syntagmax schema` does not expose the report schemas | Add `schema analyze/change/trace` subcommands printing the shipped schema files. |
| D4 | Code Review LOW | Low | `json_output.json_name` is only used by its unit test | Use it for default file naming or remove it. |
| D5 | Code Review LOW | Low | `jsonschema` is used by tests but not declared in the `dev` dependency group (it arrives transitively via `mcp`) | `uv lock` in this environment rewrites unrelated `uv.lock` entries; declare it with a matching uv version. |
| D6 | Code Review LOW | Low | No test for `--json --warnings-as-errors` when warnings are actually present | Add a fixture that triggers a warning and assert the FatalError path matches Markdown mode. |
| D7 | Known limitation | Low | Without `--json`, `logging` output still goes to stdout (RichHandler default), as before | Pre-existing; consider moving logs to stderr globally in a separate, breaking-ish change. |
| D8 | Known limitation | Low | `change baseline` and `ai` commands have no JSON output | Out of scope (no report); revisit if automation needs them. |
| D9 | Known limitation | Low | `report.j2` references `report.ai_results`, which is not a `Report` field, so it is not in the analyze JSON | Align the template and dataclass, then add to schema. |

## Suggested Follow-up
D1-D3 are candidates for a `json-output-v2` spec (additive keys and schema exposure). D5 and D6 are small chores.
