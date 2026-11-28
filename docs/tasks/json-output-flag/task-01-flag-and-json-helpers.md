---
generated-by: "Split Tasks"
source: docs/specs/json-output-flag.md
generated-at: 2026-11-28T15:50:00+02:00
inputs-ready: false
completed: false
status: done
---

# Task 01: Global `--json` flag, `Params`, JSON helper module, stderr switch

- [x] **Completion**
- **Source spec**: `docs/specs/json-output-flag.md`
- **Depends on**: `None`
- **Blocks**: `task-02-analyze-json.md`, `task-03-change-json.md`, `task-04-trace-json.md`, `task-05-publish-rejection.md`
- **Parallelism**: `Run sequentially: every other task depends on this contract`

## Objective
Add the global `--json` option, carry it in `Params`, create `syntagmax/json_output.py`, and route human-readable output (rich `pprint` and the `logging` `RichHandler`) to stderr in JSON mode. (Task Outline 1.)

## Scope & Traceability
- **Requirements / acceptance criteria**: Req 1, 5, 10; Proposed Solution (flag, helper module, output separation)
- **Testing & risk strategy items**: stdout purity (incl. `logging`); risk "stderr redirection affects Markdown mode"; non-ASCII round trip; flag matrix (with/without `--json`)
- **Out of scope**: any per-command serializer, schemas, docs.

## Implementation Guidance
- **Files to create or modify**:
  - `src/syntagmax/params.py`: add `json_output: NotRequired[bool]` to `Params` (the Click parameter is named `json_output` to avoid shadowing the `json` stdlib module; this is the "`Params.json`" of the spec). Commands read it with `obj.get('json_output')` so tests constructing partial `Params` keep working.
  - `src/syntagmax/cli.py`: add `@click.option('--json', 'json_output', is_flag=True, help='Emit machine-readable JSON reports instead of Markdown/CSV')` on `rms`. When set, build the logging handler as `RichHandler(console=Console(stderr=True))` (it currently defaults to stdout) and call `u.use_stderr()`. Because `rms()` runs in-process under `CliRunner` in tests, `rms()` must set the console state on **every** invocation (`u.use_stderr(bool(json_output))`, i.e. rebind to `Console(stderr=True)` or back to `Console()`), so a previous `--json` run never leaks stderr state into later runs. `log_utils.configure_log_display` only changes levels of the existing `RichHandler`, so it keeps the stderr console. Do not change `process_result` (exit-code semantics from `docs/specs/analyze-exit-code.md` must stay identical).
  - `src/syntagmax/utils.py`: add `use_stderr()` which rebinds module global `console = Console(stderr=True)` (`pprint` reads the global at call time). Default stays stdout.
  - `src/syntagmax/json_output.py` (new): `SCHEMA_VERSION = 1`; `to_jsonable(obj)` normalising `benedict`/`dict`, tuples, `Enum` (its `.value`), `Path`, `date`/`datetime` (isoformat) and dataclasses; `envelope(command: str, **data) -> dict` (`{'schema_version': 1, 'command': command, **data}`); `dumps(doc) -> str` (`json.dumps(to_jsonable(doc), indent=2, ensure_ascii=False) + '\n'`); `json_name(path: str) -> str` swapping the suffix to `.json`; `emit(doc, output: str) -> None` (`console` -> `sys.stdout.write`; otherwise `mkdir(parents=True)` + UTF-8 write); `load_schema(name: str) -> dict` reading `resources/schemas/<name>.schema.json` via `Path(__file__).parent`.
  - `pyproject.toml`: _(not done)_ `jsonschema` is already installed transitively via `mcp`, and `uv lock` in this environment rewrites unrelated `uv.lock` entries; the tests use the transitive dependency and the dev group is left unchanged.
- **Data/API/UI behaviour**: keys are lowercase snake_case, not localized. UTF-8 output without ASCII escaping.
- **Established patterns to follow**: option wiring in `cli.py::rms`; resource lookup like `Report.render` (`Path(__file__).parent / 'resources'`).
- **Constraints and non-goals**: Markdown mode must remain byte-identical; stderr switching only when `--json` is set.

## Verification Requirements
- **Automated tests**: `tests/test_json_output.py` (new): unit tests for `to_jsonable` (benedict, Enum, Path, date, tuple), `envelope`, `dumps` (Cyrillic preserved, trailing newline), `json_name` (`report.md`->`report.json`, `x.csv`->`x.json`, no suffix), `emit` to a file in a missing parent dir and to console (`capsys`). CLI tests with `CliRunner` (click 8.4, `result.stdout`/`result.stderr` separate): `syntagmax --json init`-style non-report command exits 0 and prints no JSON; `u.pprint` goes to stderr only under `--json`, and a `--json` invocation followed by a plain invocation in the same process prints to stdout again (no state leak); a `lg.warning` emitted under `--json` lands in stderr, not stdout; without `--json`, pprint still goes to stdout (default unchanged).
- **Manual / integration checks**: `uv run syntagmax --help` lists `--json`.
- **Risk coverage**: stdout purity (logging + pprint); default behaviour unchanged.
- **Demo command**: `uv run pytest tests/test_json_output.py -q && uv run syntagmax --help | grep -- --json`
- **Expected result**: tests pass; help line for `--json` shown.

## Handoff Notes
Interface for tasks 02-05: `from syntagmax import json_output as jo`; `jo.envelope`, `jo.emit`, `jo.json_name`, `jo.load_schema`; flag read as `obj.get('json_output')`. Test helper for tasks 02-04 can live in `tests/test_json_output.py` or a small `tests/json_helpers.py` created here (project builder, `validate(doc, schema_name)` using `jsonschema.validate`).
