# Code Review: Global `--json` Output Flag (`json-output-flag`)

**Reviewed**: 2026-11-28
**Commit Range**: `cb0b3ab..4391dbd` (local-only review of `docs/specs/json-output-flag.md`)
**Branch**: `multiple-vg-issues`
**Decision**: APPROVE with comments

## QA & Verification Guidance
- **Risk Assessment & Migration Notes**: Low risk. The change is additive and gated behind the new global `--json` CLI flag; default Markdown and CSV behaviour is unchanged. No configuration keys, database migrations, or environment variables are introduced. Rollback is a clean revert of the feature commit. `src/syntagmax/resources/schemas/*.schema.json` are included in the wheel via `[tool.hatch.build.targets.wheel]` (`packages = ["src/syntagmax"]`).
- **Behavioral Changes to Verify**:
  - Global `--json` flag placed before the subcommand (`syntagmax --json <cmd>`) switches `analyze`, `change report`, and `trace` output to UTF-8 JSON (`schema_version: 1`, `command`, snake_case keys) and writes `.json` default files instead of `.md`/`.csv`.
  - In `--json` mode, `u.pprint` and `RichHandler` logging are routed to `stderr` so `--output console` emits a single parseable JSON document on `stdout`.
  - `publish --json` fails immediately with `FatalError` before input validation or config loading; non-report commands (`init`, `edit`, `ci`, `ai`, `mcp`, `schema`, `change baseline`) ignore `--json`.
  - `analyze --json` preserves exit code `1` when errors are present and `0` when clean or suppressed via `--suppress-tracing`.
  - `change report --json` emits one JSON document containing all records for `--output console` and `--single`, one `.json` file per record in the `--output` directory without `--single`, and a valid document with `records: []` when no changes are detected.
- **Testing Hints for QA**:
  1. Run `syntagmax --json --log debug analyze --output console` on a project with reference errors: confirm `stdout` parses as a single JSON object matching `analyze.schema.json`, logs and summary appear on `stderr`, and the exit code is `1`.
  2. Run `syntagmax --json change report --base HEAD~1 --target HEAD --output console` on a multi-record repository, with and without `--summary`, and on a commit touching no tracked files: confirm `stdout` is a single JSON object (no `--- <filename> ---` separators) and no-changes emits `"records": []` with the warning on `stderr`.
  3. Run `syntagmax --json publish --all` (both inside and outside a valid project): confirm immediate failure with a clear error message mentioning `--json` and no output files written.
  4. Run `syntagmax --json trace --child REQ --parent SYS --output console` with and without `[trace] plugins` configured: confirm JSON output matches `trace.schema.json` when no plugins are configured, and plugins take over with a `stderr` note when configured.

## Technical Summary
The implementation satisfies all requirements of `docs/specs/json-output-flag.md` cleanly: `json_output.py` provides central envelope, normalization, and emission helpers; `Report.to_dict()`, `change_record_to_dict()` / `change_document()`, and `TraceMatrix.to_dict()` serialize directly from domain objects without drift from the three shipped JSON Schemas; `stdout` purity is maintained via per-invocation `u.use_stderr(json_output)` and a `stderr`-bound `RichHandler`; and `change_render.py` and `docs/reference/CLI.md` preserve their existing CRLF line endings.

## Findings

### CRITICAL
None

### HIGH
None

### MEDIUM
None

### LOW
1. **Unused helper `json_name` in `src/syntagmax/json_output.py`** (`src/syntagmax/json_output.py#L53-L56`):
   `json_name(path)` is defined and unit-tested in `tests/test_json_output.py`, but is not called anywhere in `src/syntagmax/` because each command constructs its default `.json` filename directly (`cli.py`, `cli_change.py`, `cli_tools.py`). Consider either using it where default paths are derived or removing it to avoid dead code.
2. **Undeclared `jsonschema` test dependency** (`tests/json_helpers.py#L7`):
   The new schema-validation tests import `jsonschema`, which is present in the environment as a transitive dependency rather than declared in `[dependency-groups] dev` in `pyproject.toml`. Declaring `jsonschema` in the `dev` dependency group would make the test requirement explicit.
3. **Minor test coverage gaps for edge cases** (`tests/test_json_output_analyze.py`, `tests/test_json_output_change.py`):
   - `test_warnings_as_errors_with_json` only exercises the zero-warning path; adding a case where a warning triggers `FatalError` under `--json` would verify `stderr` error reporting and exit code `1`.
   - `analyze --json` tests do not populate `impact`, `tasks_summary`, or `--render-tree` (`tree_text`), so those branches rely on schema/type inspection rather than end-to-end assertions.

## Validation Results

| Check | Result | Notes |
|---|---|---|
| Type check | Skipped | No type-checker configured in `pyproject.toml` |
| Lint (`uv run ruff check .`) | Pass (for change) | 11 pre-existing errors in unrelated test files (`tests/test_blocks.py`, `tests/test_change_binary.py`, `tests/test_change_worktree.py`, `tests/test_cli_publish.py`, `tests/test_extract.py`); 0 errors in changed/added files |
| Tests (`uv run pytest tests -q`) | Pass (for change) | 1325 passed, 12 failed; all 12 failures are pre-existing in `tests/test_change_baseline.py` due to missing git committer identity in the environment |
| Build | Skipped | Verified wheel packaging config in `pyproject.toml` (`packages = ["src/syntagmax"]`) and tracked schema files |

## Files Reviewed
- `CHANGELOG.md` — Modified
- `README.md` — Modified
- `docs/reference/CLI.md` — Modified (CRLF preserved)
- `docs/reference/json-output.md` — Added
- `src/syntagmax/change_render.py` — Modified (CRLF preserved)
- `src/syntagmax/cli.py` — Modified
- `src/syntagmax/cli_change.py` — Modified
- `src/syntagmax/cli_publish.py` — Modified
- `src/syntagmax/cli_tools.py` — Modified
- `src/syntagmax/json_output.py` — Added
- `src/syntagmax/params.py` — Modified
- `src/syntagmax/report.py` — Modified
- `src/syntagmax/resources/schemas/analyze.schema.json` — Added
- `src/syntagmax/resources/schemas/change.schema.json` — Added
- `src/syntagmax/resources/schemas/trace.schema.json` — Added
- `src/syntagmax/trace.py` — Modified
- `src/syntagmax/utils.py` — Modified
- `tests/json_helpers.py` — Added
- `tests/test_json_output.py` — Added
- `tests/test_json_output_analyze.py` — Added
- `tests/test_json_output_change.py` — Added
- `tests/test_json_output_docs.py` — Added
- `tests/test_json_output_publish.py` — Added
- `tests/test_json_output_trace.py` — Added
- `tests/test_params.py` — Modified
