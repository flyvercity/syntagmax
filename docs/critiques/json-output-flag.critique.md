---
status: applied
target: docs/specs/json-output-flag.md
target-revision: 081a1a8
---

# Critique: Global `--json` Output Flag

**Target:** `docs/specs/json-output-flag.md` (revision `081a1a8`)
**Scope:** Specification-level review

## Executive Summary

The specification in `docs/specs/json-output-flag.md` defines a coherent, well-scoped design for machine-readable JSON output across `analyze`, `change`, and `trace`. Serializing directly from the domain data structures (`Report`, `ChangeReportData`, `TraceMatrix`) rather than parsing rendered Markdown, shipping JSON Schemas under `src/syntagmax/resources/schemas/`, and preserving `analyze` exit-code semantics via `process_result` are all sound architectural choices.

However, verification against the current implementation under `src/syntagmax/` reveals four blocking specification gaps that would break stdout purity or produce invalid/missing JSON in real runs:

1. `RichHandler()` in `src/syntagmax/cli.py` writes Python `logging` output to **stdout** by default, so redirecting only `u.pprint` in `src/syntagmax/utils.py` will not keep stdout clean in `--json --output console` mode.
2. `change_report` in `src/syntagmax/cli_change.py` returns early without writing any output when no changes are detected.
3. `change_report` in `src/syntagmax/cli_change.py` prints multiple reports separated by `--- <filename> ---` when `--output console` is used across multiple input records without `--single`.
4. Requirement 4's rule that an explicit `--output` path is used as given does not account for `change report` (without `--single`), where `--output` is a directory rather than a file path.

Resolving these items and clarifying the remaining recommendations and questions will make the specification ready for task splitting.

---

## Product Lens Findings

### 1b. User Value Assessment & 1d. Edge Cases & User Experience

#### P1 — `trace --json` with `trace_plugins` or `--delimiter` is underspecified in Requirements (💡 Recommendation)
- **Observation:** `docs/specs/json-output-flag.md` notes under *Proposed Solution* that when `trace_plugins` are configured, plugins take over and `--json` does not apply. However, this is omitted from *Requirements*, and there is no stated behaviour for `syntagmax --json trace --output console` when `trace_plugins` is active (the user receives no JSON on stdout) or when `--delimiter` is passed alongside `--json`.
- **Suggestion:** Promote the `trace_plugins` precedence rule to *Requirements*, specify that a warning is emitted to stderr when `--json` is suppressed by `trace_plugins` (or error clearly if `--output console` is also requested), and state that `--delimiter` is ignored in `--json` mode.

#### P2 — `trace` JSON representation of `linked_id` (`--flat`) and `record_names` (💡 Recommendation)
- **Observation:** In `src/syntagmax/trace.py`, `TraceRecord.linked_id` is a `"; "`-delimited string when `flat=True` (and `""` when unlinked), and `TraceMatrix.record_names` is populated on the dataclass (`trace.py`) even though `render_trace_csv` omits it. For programmatic consumers, a `"; "`-joined string in `--flat` mode is less ergonomic than a JSON array, and `record_names` inclusion is currently unspecified.
- **Suggestion:** Clarify in the spec whether `TraceMatrix.to_dict()` emits `linked_id` as a string (mirroring CSV) or a list in `--flat` mode, and whether `record_names` is included in the JSON payload.

#### P3 — `change report` timestamp format and resolved commit hashes (🤔 Question)
- **Observation:** In `src/syntagmax/cli_change.py`, `generated_at` is formatted as `'%Y-%m-%d %H:%M UTC'` (non-ISO-8601), and `ChangeReportData.base_revision` / `target_revision` store the raw CLI strings (e.g., `HEAD~1`) rather than the resolved hashes (`base_hash`, `target_hash`).
- **Question:** Should `generated_at` in JSON use ISO-8601 (e.g., `2026-11-28T13:30:00Z`), and should resolved `base_hash` / `target_hash` be included alongside `base_revision` / `target_revision`?

#### P4 — `syntagmax schema` subcommand interaction (🤔 Question)
- **Observation:** `src/syntagmax/cli_tools.py` already provides `syntagmax schema publish` and `syntagmax schema config` to print JSON Schemas to stdout. Requirement 3 specifies that `schema` ignores `--json`.
- **Question:** Is shipping the new report schemas in `src/syntagmax/resources/schemas/` and `docs/reference/json-output.md` sufficient for v1, or should `syntagmax schema` eventually expose report schemas as well?

---

## Engineering Lens Findings

### 2a. Architecture Soundness & 2b. Failure Mode Analysis

#### E1 — `change report --output console` with multiple input records violates single-JSON-document stdout purity (🎯 Must-Address)
- **Observation:** In `src/syntagmax/cli_change.py`, when `output_path == 'console'` and `len(reports) > 1` (multiple input records without `--single`), the command prints `\n--- {filename} ---\n` before each report. Requirement 5 and *Testing & Risk Strategy* require `--json --output console` stdout to parse as a **single JSON document**.
- **Suggestion:** Define the multi-record console contract for `change report --json`: either wrap all records in a single JSON envelope (with a `records` array) whenever `output == 'console'` (and/or `--single`), or reject `--json --output console` without `--single` when multiple input records exist.

#### E2 — Requirement 4 conflicts with `change report` directory-based `--output` semantics (🎯 Must-Address)
- **Observation:** Requirement 4 states: *"An explicit `--output` path is used as given."* In `src/syntagmax/cli_change.py`, without `--single`, `--output` is treated as a **directory** (`out_dir = Path(output_path)`) inside which per-record files (`<safe_name>-<base>-to-<target>-<date>.md`) are created.
- **Suggestion:** Refine Requirement 4 to distinguish file-based outputs (`analyze`, `trace`, `change report --single`)—where an explicit `--output` file path is used as given—from directory-based multi-file output (`change report` without `--single`), where `--output` is the target directory containing `.json` files.

#### E3 — `Params` `TypedDict` compatibility and `json` key access (💡 Recommendation)
- **Observation:** `src/syntagmax/params.py` defines `Params(TypedDict)`, and numerous tests instantiate `Params(...)` with only a subset of keys (e.g., `Params(verbose=False, render_tree=False, ai=False)`). In `src/syntagmax/cli.py`, `rms()` builds `ctx.obj = Params(**kwargs)`. Also, `json` collides with the Python standard library module name if used directly as a function parameter name.
- **Suggestion:** Add `json: NotRequired[bool]` to `Params` in `src/syntagmax/params.py` (matching `log_level` and `warnings_as_errors`), name the Click option parameter `json_output` (or similar) while storing `'json'` if desired, and read `obj.get('json')` rather than `obj['json']` in commands so callers constructing `Params` without `'json'` do not raise `KeyError`.

#### E4 — Non-JSON-native types and `Report` field coverage in serializers (💡 Recommendation)
- **Observation:** `Report` (`src/syntagmax/report.py`) contains `benedict` instances (`metrics`, `metrics_by_input`, `impact`), `tree_text`, `tasks_summary`, and `report_config`, while `src/syntagmax/resources/report.j2` also renders `ai_results` when present. `ChangeReportData` (`src/syntagmax/change_render.py`) and `Artifact.fields` can contain `datetime.date`, `datetime.datetime`, `Path`, or `Enum` (`FileStatus`) values.
- **Suggestion:** Explicitly specify in *Proposed Solution* that serializers normalize `benedict`, `Enum`, `Path`, and `date`/`datetime` values to JSON-native primitives, and clarify which `Report` fields (`tree_text`, `tasks_summary`, `ai_results`) are included in `Report.to_dict()`.

#### E5 — `publish --json` check ordering (💡 Recommendation)
- **Observation:** `src/syntagmax/cli_publish.py` validates `records`/`--all` and `--date-suffix` and calls `u.load_config_or_exit` before rendering. If `--json` is checked after config loading, running `syntagmax --json publish` outside a project fails with `"Configuration file ... does not exist"` instead of the `--json` rejection error.
- **Suggestion:** Specify that `publish` checks `obj.get('json')` at entry (before argument and config validation) and raises `FatalError`.

### 2f. Operational Readiness & Documentation

#### E6 — Documentation alignment with repository conventions (💡 Recommendation)
- **Observation:** Task Outline item 6 covers `docs/reference/json-output.md`, CLI reference (`docs/reference/CLI.md`), `README.md`, and `CHANGELOG.md`, whereas *Requirements* only mentions `docs/reference/`.
- **Suggestion:** Add `docs/reference/CLI.md`, `README.md`, and `CHANGELOG.md` updates explicitly to *Requirements* (matching `docs/specs/analyze-exit-code.md`) so documentation scope is tracked as a formal requirement.

---

## Cross-Lens Insights

#### X1 — `RichHandler` writes Python `logging` to stdout, breaking stdout purity (🎯 Must-Address)
- **Convergence:** Product (reliable machine-readable stdout in `--json --output console`) × Engineering (`RichHandler` stream configuration in `src/syntagmax/cli.py`).
- **Observation:** In `src/syntagmax/cli.py`, `rms()` configures `handler = RichHandler()`, whose underlying `rich.console.Console` defaults to `stderr=False` (stdout). Every `lg.info`, `lg.warning`, and `lg.error` call—including `lg.info(f'Changing working directory to: {ctx.obj["cwd"]}')` in `rms()` itself and all pipeline logs—writes to **stdout**. Switching only `u.pprint` in `src/syntagmax/utils.py` leaves stdout polluted by log messages whenever logging is enabled.
- **Suggestion:** Update the spec to require that in `--json` mode, **both** `u.pprint` (`src/syntagmax/utils.py`) and `RichHandler` (`src/syntagmax/cli.py`, e.g., `RichHandler(console=Console(stderr=True))`) write to `stderr`.

#### X2 — `change report` early return on no changes produces empty stdout / no `.json` file (🎯 Must-Address)
- **Convergence:** Product (predictable automation contract when comparing identical revisions) × Engineering (control flow in `src/syntagmax/cli_change.py`).
- **Observation:** In `src/syntagmax/cli_change.py`, when `not record_names`, `change_report` prints a yellow warning via `u.pprint` and returns early without writing any file or printing to stdout. In `--json` mode, a downstream consumer invoking `syntagmax --json change report --base A --target A --output console` would receive empty stdout (invalid JSON), or no `.json` file at the expected path.
- **Suggestion:** Specify that in `--json` mode, when no changes are detected (`not record_names`), `change report` still emits a valid JSON envelope (with empty change data / `records: []`) to stdout or the output file, while keeping the warning on `stderr`.

---

## Findings Summary Table

| ID | Lens | Severity | Category | Finding | Suggestion |
|----|------|----------|----------|---------|------------|
| X1 | Both | 🎯 | Stdout Purity × Logging | `RichHandler()` in `cli.py` defaults to stdout, polluting `--json --output console` even if `u.pprint` switches to stderr | Route both `RichHandler` (`cli.py`) and `u.pprint` (`utils.py`) to stderr when `--json` is set |
| X2 | Both | 🎯 | Edge Cases × Control Flow | `change_report` returns early on `not record_names` without emitting JSON or writing a file | Emit a valid empty JSON envelope in `--json` mode when no changes are detected |
| E1 | Engineering | 🎯 | Architecture × Stdout Purity | `change_report --output console` with multiple records prints `--- filename ---` separators and multiple payloads | Define a single-envelope JSON structure for multi-record console output (or require `--single`) |
| E2 | Engineering | 🎯 | Contract Consistency | Requirement 4 says explicit `--output` path is used as given, but `change_report` treats `--output` as a directory without `--single` | Distinguish file-path `--output` (`analyze`, `trace`, `change --single`) from directory `--output` (`change` multi-file) |
| P1 | Product | 💡 | Edge Cases & UX | `trace_plugins` override and `--delimiter` interaction are omitted from Requirements | State `trace_plugins` precedence (with stderr warning) and `--delimiter` ignore rule in Requirements |
| P2 | Product | 💡 | Data Contract | `trace` JSON representation of `linked_id` (`--flat`) and `record_names` is unspecified | Clarify whether `linked_id` is a string or list in `--flat` mode and whether `record_names` is included |
| E3 | Engineering | 💡 | Type Safety | `Params` (`params.py`) is instantiated with partial keys in tests; `obj['json']` risks `KeyError` | Add `json: NotRequired[bool]` to `Params` and use `obj.get('json')` |
| E4 | Engineering | 💡 | Serialization | `Report` and `Artifact.fields` contain `benedict`, `date`/`datetime`, `Path`, and `Enum` values; `tasks_summary`/`ai_results` coverage is unclear | Specify primitive normalization for non-JSON types and list exact `Report.to_dict()` fields |
| E5 | Engineering | 💡 | Failure Modes | `publish --json` checked after config load would report missing config instead of `--json` rejection | Check `obj.get('json')` at the start of `publish` before config/arg validation |
| E6 | Engineering | 💡 | Operational Readiness | `CLI.md`, `README.md`, and `CHANGELOG.md` are in Task Outline but not in Requirements | Add `docs/reference/CLI.md`, `README.md`, and `CHANGELOG.md` updates to Requirements |
| P3 | Product | 🤔 | Data Contract | `change_report` uses non-ISO `generated_at` and raw revision strings instead of resolved hashes | Confirm whether JSON uses ISO-8601 `generated_at` and includes resolved `base_hash`/`target_hash` |
| P4 | Product | 🤔 | Scope & Discoverability | `syntagmax schema` ignores `--json` and does not expose report schemas | Confirm whether `syntagmax schema` exposure of report schemas is deferred beyond v1 |

---

## Verdict

⚠️ **PROCEED WITH UPDATES**: The core architecture is sound, but the four 🎯 Must-Address items (`X1`, `X2`, `E1`, `E2`) should be resolved in `docs/specs/json-output-flag.md` before splitting tasks.
