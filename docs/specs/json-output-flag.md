---
generated-by: "Plan Spec"
source: docs/seed/json-output-flag.md
generated-at: 2026-11-28T13:30:00Z
status: implemented
critiqued-revision: 081a1a8
---

# Spec: Global `--json` Output Flag

## Problem Statement
Reports are produced only as Markdown (or CSV for `trace`), which is hard for other programs to consume. A global `--json` flag should make the tool emit machine-readable JSON instead.

## Requirements
1. A global flag `--json` (on the `rms` group, stored in `Params`) switches report output to JSON. Without it, behaviour is unchanged.
2. Supported commands: `analyze`, `change` (including `--summary` and `--single`), and `trace`.
3. `publish --json` fails with a clear error (a published document is not a report). Commands that produce no report (`init`, `edit`, `ci`, `ai`, `mcp`, `schema`) ignore the flag.
4. Default JSON file names mirror the Markdown/CSV defaults with a `.json` extension (e.g. `report.json`). For file-valued `--output` (`analyze`, `trace`, `change report --single`) the explicit path is used as given. For `change report` without `--single`, `--output` remains a directory (as today) and one `.json` file per input record is written into it. `--output console` writes JSON to stdout.
5. In `--json` mode, stdout carries only JSON when output is `console`. Human-readable status/progress/warning messages go to stderr. This covers both `u.pprint` output and Python `logging` output (the `RichHandler` configured in `cli.py` writes to stdout by default and must be redirected to stderr in `--json` mode).
5a. `change report --json` always produces well-formed JSON documents with a top-level `records` array. A per-record file contains exactly one record. `--single` and `--output console` produce one document containing all records (no `--- <filename> ---` separators in JSON mode). When no changes are detected, a valid document with `records: []` is still emitted (to stdout, or to the consolidated output file path); the "No changes detected" warning goes to stderr.
6. Every JSON report is an object with `schema_version` (integer, starting at 1), `command`, and data fields mirroring the Markdown/CSV content. Keys are lowercase snake_case and not localized; text values follow `--lang`.
7. Change reports include text and structured before/after values; images are referenced by path, not embedded. `--summary` omits content, as in Markdown.
8. JSON Schema files for each report ship with the package and are documented in `docs/reference/` with an example per report.
9. `analyze` exit code semantics (see `analyze-exit-code` spec) are independent of output format.
10. No config-file key; CLI only.

## Background
- Global options are defined on `rms` in `cli.py`; `Params` in `params.py`.
- `analyze`: `Report` dataclass (`report.py`) with `errors`, `metrics`, `metrics_by_input`, `impact`, `tasks_summary`; `Report.render()` produces Markdown, `analyze` writes `<output_path>/report.md`.
- `change`: `cli_change.py` builds report data, then `render_change_report` / `render_summary_report` (`change_render.py`); writes one file per record or a consolidated file.
- `trace`: `cli_tools.py::trace` builds a `TraceMatrix` (`trace.py`) and writes CSV/TSV via `render_trace_csv`, or delegates to trace plugins when configured. Its default format is CSV, not Markdown; it is included because the original request named tracing.
- `publish`: `render_block_tree` produces a Markdown document with images for pandoc.
- Status messages use `u.pprint` (rich).

## Proposed Solution
- Add `--json` to the `rms` group and `Params`.
- New module `syntagmax/json_output.py` with helpers: envelope builder (`schema_version`, `command`), JSON serialization (UTF-8, `ensure_ascii=False`, indented), file/console writer, and an output-name helper that swaps the extension.
- Serializers beside existing renderers, working from the existing data objects (not by parsing Markdown): `Report.to_dict()`, change-report data `to_dict()`, `TraceMatrix.to_dict()`.
- Command wiring: each supported command chooses renderer by `obj['json']`. `publish` raises a clear `FatalError` when the flag is set.
- Output separation: in JSON mode, `u.pprint` writes to stderr (single switch in `utils.py`) and the logging `RichHandler` in `cli.py` is built on a stderr console, so stdout stays clean.
- Trace plugins: when `trace_plugins` are configured, plugins take over exactly as today and `--json` does not apply to them (documented).
- Schemas: `src/syntagmax/resources/schemas/<report>.schema.json`, validated in tests against real output; documented in `docs/reference/json-output.md`.

```mermaid
flowchart LR
    CLI["--json"] --> P[Params.json]
    P --> A[analyze]
    P --> C[change]
    P --> T[trace]
    P --> PB[publish: error]
    A --> RA[Report.to_dict]
    C --> RC[change data to_dict]
    T --> RT[TraceMatrix.to_dict]
    RA & RC & RT --> J[json_output: envelope + writer]
    J --> F[.json file]
    J --> O[stdout if console]
```

## Testing & Risk Strategy
- Per command: JSON output parses, validates against its JSON Schema, and carries the same facts as the Markdown/CSV (counts of errors, artifacts changed, matrix rows).
- Flag matrix: with/without `--json`; `--output console`; explicit output; `--summary`; `--single`; `--lang ru` (text localized, keys not).
- Stdout purity: `--json --output console` stdout parses as a single JSON document even when warnings occur (they appear on stderr), including `logging` warnings/info and the "no changes" case.
- `change report --json`: multi-record console output is one document; no-changes yields `records: []`; non-`--single` file output writes one `.json` per record into the `--output` directory.
- `publish --json` errors clearly; non-report commands ignore the flag.
- Non-ASCII content (Cyrillic) survives round-trip.
- Risk: large scope. Mitigation: staged tasks; Markdown paths untouched.
- Risk: schema drift between serializers and schema files. Mitigation: tests validate real output against shipped schemas.
- Risk: stderr redirection of `pprint` affects Markdown mode. Mitigation: only switch in JSON mode; test default behaviour unchanged.
- Run `pytest tests`; no errors or warnings.

## Task Outline
1. Flag, `Params` plumbing, JSON helper module, stderr switch.
2. `analyze` JSON output and schema.
3. `change` JSON output (full, summary, single) and schema.
4. `trace` JSON output and schema.
5. `publish` rejection and flag-ignoring commands.
6. Documentation (`docs/reference/json-output.md`, CLI reference, README) and changelog.

Dependency: 1 first; 2-4 can then proceed independently; 5-6 last.

## Resolved Decisions
- `analyze`, `change`, `trace` in scope; `publish` rejects: Q1 `default-applied`.
- `.json` names next to Markdown defaults; `console` prints JSON: Q2 `default-applied`.
- Status messages to stderr in JSON mode: Q3 `default-applied`.
- Versioned, snake_case, non-localized keys: Q4 `default-applied`.
- JSON Schema files plus reference docs and tests: Q5 `default-applied`.
- Serializers beside renderers: Q6 `default-applied`.
- Images by path, `--summary` omits content: Q7 `default-applied`.
- No config key: Q8 `default-applied`.
- One spec, staged tasks: Q9 `default-applied`.
- Schemas chosen by the planner and documented: from seed feedback (Gate Input, question 3).
- Note: the seed feedback said "all commands that generate Markdown". `trace` generates CSV, but it is kept in scope because the original PR text names tracing.
