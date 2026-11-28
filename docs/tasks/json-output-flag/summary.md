# Task Summary: Global `--json` Output Flag

- **Source spec**: `docs/specs/json-output-flag.md`
- **Task directory**: `docs/tasks/json-output-flag/`
- **Status**: `ready`

## Execution Order
1. `task-01-flag-and-json-helpers.md` - flag, `Params`, `json_output.py`, stderr switch (contract for all others).
2. `task-02-analyze-json.md`, `task-03-change-json.md`, `task-04-trace-json.md` - independent per-command serializers and schemas.
3. `task-05-publish-rejection.md` - small, independent after 01.
4. `task-06-docs-and-changelog.md` - last, needs real outputs.

## Dependencies & Parallel Work
- **Sequential constraints**: 01 -> {02, 03, 04, 05} -> 06.
- **Safe parallel groups**: 02 || 03 || 04 || 05.
- **Shared-file / integration warnings**: 02 owns `cli.py::analyze`/`report.py`; 03 owns `cli_change.py`/`change_render.py`; 04 owns `cli_tools.py::trace`/`trace.py`; 05 owns `cli_publish.py`. Task 01 owns `cli.py::rms`, `utils.py`, `params.py`, `pyproject.toml`. `resources/schemas/` gets one file per task (no overlap).

## Coverage Map
| Spec requirement / acceptance criterion | Risk or testing-strategy item | Task(s) | Verification evidence |
|---|---|---|---|
| 1 flag + Params | default behaviour unchanged | 01 | `tests/test_json_output.py` |
| 2 supported commands | per-command JSON valid and equivalent | 02, 03, 04 | per-command tests |
| 3 publish rejects; others ignore | publish error; ignored commands | 05 | `tests/test_json_output_publish.py` |
| 4 file names / output semantics | flag matrix | 01 (`json_name`), 02, 03, 04 | per-command tests |
| 5 stdout/stderr (incl. logging) | stdout purity | 01, 02, 03, 04 | stdout `json.loads` tests |
| 5a change records contract | multi-record console, no-changes, per-record files | 03 | `tests/test_json_output_change.py` |
| 6 envelope, snake_case, localization | `--lang ru`, Cyrillic | 01, 02 | analyze tests (e), unit tests |
| 7 change content, images, summary | `--summary` omits content | 03 | change unit tests |
| 8 schemas + docs + examples | schema drift | 02, 03, 04, 06 | schema validation, docs test |
| 9 exit code independence | exit code | 02 | tests (a), (f) + `test_analyze_exit_code.py` |
| 10 no config key | - | 01 | no config change (review) |

## Shared Test and Demo Setup
`uv run pytest tests`, `uv run ruff check`. Project builders in `tmp_path` as in `tests/test_analyze_exit_code.py`. `jsonschema` (dev dependency, added in task 01) validates documents with `jo.load_schema`. Baseline: 12 pre-existing failures in `tests/test_change_baseline.py` (git binary in this environment) and 11 pre-existing ruff errors in other files; no new ones allowed.

## Integration Checkpoint
1. `uv run pytest tests` - only the 12 baseline failures remain. 2. `uv run ruff check` - 11 baseline errors, none in touched files. 3. `uv run syntagmax --json analyze --output console` on a sample project parses with `python -m json.tool`.

## Open Questions
- None (deferred: ISO-8601 `generated_at` and resolved hashes for `change`, `syntagmax schema` exposure of report schemas, `record_names` in trace JSON).
