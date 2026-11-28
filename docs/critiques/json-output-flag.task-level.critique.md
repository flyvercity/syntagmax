---
status: applied
target: docs/specs/json-output-flag.md, docs/tasks/json-output-flag/
target-revision: b9f78c7
---

# Task-Level Critique: Global `--json` Output Flag

- **Target Specification:** `docs/specs/json-output-flag.md`
- **Target Tasks:** `docs/tasks/json-output-flag/` (`summary.md`, `task-01` through `task-06`)
- **Target Revision:** `b9f78c7`
- **Scope:** Task-level review (`--task-level`, second critique pass)

## Executive Summary

The task breakdown in `docs/tasks/json-output-flag/` traces cleanly to `docs/specs/json-output-flag.md`: every requirement (1–10, including 5a) and Testing & Risk Strategy item maps to an explicit task and verification file in `docs/tasks/json-output-flag/summary.md`. File ownership across `task-01`–`task-06` is cleanly partitioned, dependency ordering (`01 -> {02, 03, 04, 05} -> 06`) is sound, and existing test patterns (`tests/test_analyze_exit_code.py`, `tests/test_change_report.py`, `tests/test_trace.py`, `tests/test_traces.py`, `tests/test_cli_publish.py`) and dependencies (`click` 8.4.2 with separated `result.stdout`/`result.stderr`, `jsonschema` 4.26.0 in the `uv` environment) are verified present.

Two blocking implementation and verification issues were found by checking the task guidance against `src/syntagmax/` and `tests/`:

1. **Global console state leak (`task-01-flag-and-json-helpers.md`):** `u.use_stderr()` rebinds the module-global `console` in `src/syntagmax/utils.py` to `Console(stderr=True)` without resetting it to stdout when `--json` is absent. In-process `CliRunner` runs share module globals, so any non-`--json` test running after a `--json` test will emit `u.pprint` to stderr instead of stdout.
2. **Unresolved exception choice and `CliRunner` mismatch (`task-05-publish-rejection.md`):** `task-05` leaves the `publish --json` exception type open (`FatalError` vs `RMSException`), contradicting `docs/specs/json-output-flag.md` (*Proposed Solution*: `FatalError`). Moreover, `CliRunner().invoke(rms, ...)` does not call `cli.py::main()`, so uncaught `FatalError` / `RMSException` instances populate `result.exception` while leaving `result.output` and `result.stderr` empty—which will fail any test asserting the message in `result.output` or `result.stderr`.

Resolving these two 🎯 Must-Address items before implementation will make the task set ready to execute.

---

## Product Lens Findings

### 1b. User Value Assessment & 1d. Edge Cases & User Experience

#### P1 — Standardize flag naming in `task-02` and document `change report --output` directory vs `--single` semantics in `task-06` (💡 Recommendation)
- **Associated artifacts:** `docs/tasks/json-output-flag/task-02-analyze-json.md`, `docs/tasks/json-output-flag/task-03-change-json.md`, `docs/tasks/json-output-flag/task-06-docs-and-changelog.md`, `docs/specs/json-output-flag.md` (Requirements 4, 5a)
- **Observation:** `task-02-analyze-json.md` writes `('report.json' if json else 'report.md')`, using `json` as a local variable name even though `task-01` explicitly chose `json_output` to avoid shadowing the `json` standard-library module. Additionally, in `src/syntagmax/cli_change.py`, `change report` without `--single` treats `--output` as a directory (`out_dir = Path(output_path)`), including in the no-changes branch where `task-03` writes the consolidated filename inside that directory. If a user passes a `.json` file path to `--output` without `--single`, `cli_change.py` will create a directory with that name.
- **Suggestion:** Use `json_output` consistently in `task-02-analyze-json.md` (matching `task-01`), and ensure `task-06-docs-and-changelog.md` explicitly documents the directory-vs-`--single` `--output` distinction for `change report --json` in `docs/reference/json-output.md`.

#### P2 — Inclusion of artifact body text for `added` and `removed` entries in `change` JSON (🤔 Question)
- **Associated artifacts:** `docs/tasks/json-output-flag/task-03-change-json.md`, `src/syntagmax/change_diff.py`, `src/syntagmax/change_render.py`
- **Observation:** In `task-03-change-json.md`, `modified` artifacts serialize `{id, type, file_path, changed_fields, content_changed, before_text, after_text}` when `summary=False`, whereas `added` and `removed` artifacts serialize `{id, type, file_path, fields}` without `raw_text` / `contents`. (Note also that `src/syntagmax/change_diff.py` annotates `ArtifactDiff.added` and `ArtifactDiff.removed` as 3-tuples in comments, whereas `src/syntagmax/change_render.py` unpacks them as 4-tuples `(aid, atype, blk, file_path)`.)
- **Question:** Should `added` and `removed` entries in `change.schema.json` also include the artifact body `text` when `summary=False`, or are `id`, `type`, `file_path`, and `fields` sufficient for v1?

---

## Engineering Lens Findings

### 2a. Architecture Soundness & 2b. Failure Mode Analysis

#### E1 — `task-05` leaves `publish --json` exception type unresolved and misaligns with `CliRunner` exception capture (🎯 Must-Address)
- **Associated artifacts:** `docs/tasks/json-output-flag/task-05-publish-rejection.md`, `docs/specs/json-output-flag.md` (*Proposed Solution*), `src/syntagmax/cli_publish.py`, `src/syntagmax/errors.py`, `tests/test_cli_publish.py`
- **Observation:**
  1. `docs/specs/json-output-flag.md` (*Proposed Solution*) specifies that `publish` raises a clear `FatalError` when `--json` is set, whereas `task-05-publish-rejection.md` leaves an open question (`raise FatalError(...)`? ... `RMSException -> "Failed: ..." exit 2 is also acceptable`).
  2. In `src/syntagmax/cli.py`, `FatalError` (exit 1) and `RMSException` (exit 2) are caught and formatted via `u.pprint` only in `main()`, not in `rms()`. As demonstrated in `tests/test_cli_publish.py::test_publish_docx_template_missing_raises_fatal`, `CliRunner().invoke(rms, ...)` captures uncaught `FatalError` in `result.exception` and sets `result.exit_code = 1` while leaving `result.output` and `result.stderr` empty. By contrast, all other error checks in `src/syntagmax/cli_publish.py` call `u.pprint(...)` and `sys.exit(1)` so `result.output` contains the message.
- **Suggestion:** Pin `task-05-publish-rejection.md` to `raise FatalError(['--json is not supported for publish (published output is Markdown, not a report).'])` at the entry of `cli_publish.py::publish` (matching the spec and `errors.py::FatalError`), and explicitly state in `task-05`'s Verification Requirements that `tests/test_json_output_publish.py` asserts `result.exit_code != 0` and checks `result.exception` (following `tests/test_cli_publish.py::test_publish_docx_template_missing_raises_fatal`), plus optionally a `main()` test if formatted stderr output is verified.

### 2e. Testing Strategy & Implementation Readiness

#### E2 — `src/syntagmax/change_render.py` uses CRLF line endings (💡 Recommendation)
- **Associated artifacts:** `docs/tasks/json-output-flag/task-03-change-json.md`, `src/syntagmax/change_render.py`
- **Observation:** `task-06-docs-and-changelog.md` notes CRLF preservation for `docs/reference/CLI.md`, but `src/syntagmax/change_render.py` also has CRLF line terminators. Editing it with LF-normalizing tools will produce a noisy whole-file diff.
- **Suggestion:** Add a CRLF-preservation note to `docs/tasks/json-output-flag/task-03-change-json.md` for `src/syntagmax/change_render.py`.

#### E3 — Git fixtures in `tests/test_change_report.py` and `tests/test_change_summary.py` work in this environment (💡 Recommendation)
- **Associated artifacts:** `docs/tasks/json-output-flag/task-03-change-json.md`, `tests/test_change_report.py`, `tests/test_change_summary.py`
- **Observation:** `task-03-change-json.md` hedges CLI-level verification (*"if the git fixtures work in this environment; otherwise unit-level plus CLI via monkeypatched helpers"*). Running `uv run pytest tests/test_change_report.py tests/test_change_summary.py -q` passes in this environment using `git.Repo.init(tmp_path)` fixtures.
- **Suggestion:** Remove the monkeypatched-CLI fallback hedge in `task-03-change-json.md` and require full `CliRunner` + `git.Repo.init` integration tests for multi-record console, no-changes, `--single`, `--summary`, and per-record directory output.

#### E4 — Verify `--json --log debug` stdout purity against `configure_log_display` (💡 Recommendation)
- **Associated artifacts:** `docs/tasks/json-output-flag/task-01-flag-and-json-helpers.md`, `src/syntagmax/cli.py`, `src/syntagmax/log_utils.py`
- **Observation:** `src/syntagmax/log_utils.py::configure_log_display` updates `h.setLevel(display_level)` on the `RichHandler` created in `cli.py::rms`, preserving its stderr `Console`. Adding an explicit CLI test with `--json --log debug` alongside the `lg.warning` check in `tests/test_json_output.py` guards against regressions in post-config log reconfiguration.
- **Suggestion:** Add a `--json --log debug` stdout-purity assertion to `tests/test_json_output.py` in `task-01-flag-and-json-helpers.md`.

---

## Cross-Lens Insights

#### X1 — `u.use_stderr()` in `task-01` leaks stderr state across `CliRunner` invocations and breaks non-`--json` tests (🎯 Must-Address)
- **Convergence:** Product (default non-`--json` behaviour unchanged) × Engineering (module-global state isolation in `src/syntagmax/utils.py` and `src/syntagmax/cli.py`).
- **Associated artifacts:** `docs/tasks/json-output-flag/task-01-flag-and-json-helpers.md`, `src/syntagmax/utils.py`, `src/syntagmax/cli.py`, `docs/specs/json-output-flag.md` (Requirement 1, Testing & Risk Strategy)
- **Observation:** `task-01-flag-and-json-helpers.md` specifies `u.use_stderr()`, which rebinds the module-level `console = Console(stderr=True)` in `src/syntagmax/utils.py` when `--json` is passed, and never resets `u.console` back to stdout when `--json` is omitted or in `process_result`. Because `pytest` runs all `CliRunner().invoke(rms, ...)` calls in a single Python process, any non-`--json` command invoked after a `--json` invocation will inherit `Console(stderr=True)`, breaking `task-01`'s own *"without `--json`, pprint still goes to stdout"* test and any subsequent tests that inspect `result.stdout`.
- **Suggestion:** Define `u.use_stderr(enabled: bool = True)` in `src/syntagmax/utils.py` (`console = Console(stderr=enabled)`), call `u.use_stderr(bool(json_output))` unconditionally in `cli.py::rms`, and optionally reset `u.use_stderr(False)` in `process_result` alongside `_cleanup_logging()`.

---

## Findings Summary Table

| ID | Lens | Severity | Category | Finding | Suggestion |
|----|------|----------|----------|---------|------------|
| X1 | Both | 🎯 | State Isolation × Test Reliability | `task-01` `u.use_stderr()` mutates global `u.console` without resetting on non-`--json` runs, breaking subsequent `CliRunner` stdout checks | Make `u.use_stderr(enabled: bool = True)`, call `u.use_stderr(bool(json_output))` in `rms`, and reset in `process_result` |
| E1 | Engineering | 🎯 | Failure Modes × Verification | `task-05` leaves `FatalError` vs `RMSException` undecided and overlooks that `CliRunner().invoke(rms, ...)` puts `FatalError` in `result.exception` with empty `result.output` | Pin `task-05` to `raise FatalError([...])` per spec and assert `result.exception` in `tests/test_json_output_publish.py` |
| E2 | Engineering | 💡 | Implementation Readiness | `src/syntagmax/change_render.py` has CRLF line endings not noted in `task-03` | Add CRLF-preservation note for `change_render.py` in `task-03` |
| E3 | Engineering | 💡 | Verification Readiness | `task-03` hedges on git fixtures even though `tests/test_change_report.py` and `tests/test_change_summary.py` pass in this environment | Require real `CliRunner` + `git.Repo.init` integration tests in `task-03` |
| P1 | Product | 💡 | Naming × UX Docs | `task-02` snippet shadows `json` (`if json`); `change report --output` directory vs `--single` file distinction needs clear user docs | Standardize `task-02` snippet to `json_output`; document `change report --output` directory vs `--single` in `task-06` |
| E4 | Engineering | 💡 | Testing Strategy | `configure_log_display` reconfigures `RichHandler` after config load; `--log debug` is not explicitly tested under `--json` | Add a `--json --log debug` stdout-purity test to `tests/test_json_output.py` in `task-01` |
| P2 | Product | 🤔 | Data Contract | `task-03` omits artifact body text from `added`/`removed` entries in `change` JSON (unlike `modified` `before_text`/`after_text`) | Confirm whether `added`/`removed` should include `text` when `summary=False` or keep `{id, type, file_path, fields}` |

---

## Verdict

⚠️ **PROCEED WITH UPDATES**: The task decomposition and traceability are solid, and the two 🎯 Must-Address items (`X1` in `task-01-flag-and-json-helpers.md` and `E1` in `task-05-publish-rejection.md`) are localized task-file updates that should be resolved before implementation begins.
