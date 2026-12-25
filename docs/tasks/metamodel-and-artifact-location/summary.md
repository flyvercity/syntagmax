# Task Summary: Machine-readable metamodel and artifact location in `syntagmax.api`

- **Source spec**: `docs/specs/metamodel-and-artifact-location.md`
- **Task directory**: `docs/tasks/metamodel-and-artifact-location/`
- **Status**: `ready`

## Execution Order
1. `task-01-metamodel-serializer.md` - pure function, no dependencies.
2. `task-03-inclusive-end-line.md` - independent extractor change (can run alongside 01).
3. `task-02-session-metamodel.md` - wires 01 into the facade.
4. `task-04-location-view-capabilities.md` - needs 03.
5. `task-05-docs-and-checks.md` - final docs and full checks.

## Dependencies & Parallel Work
- **Sequential constraints**: 01 -> 02; 03 -> 04; (02, 04) -> 05.
- **Safe parallel groups**: {01, 03} (disjoint files: `metamodel.py` vs `artifact.py`/`markdown.py`).
- **Shared-file / integration warnings**: tasks 02 and 04 both edit `src/syntagmax/api.py` and `tests/test_api.py`; run them one after the other with append-only edits. Task 03's write-seam regression goes into its own test file to avoid touching `tests/test_api.py`.

## Coverage Map
| Spec requirement / acceptance criterion | Risk or testing-strategy item | Task(s) | Verification evidence |
|---|---|---|---|
| R1, R2, R9, R10 (seed 1) | JSON round-trip, no-metamodel, no side effects | 01, 02 | `tests/test_metamodel_export.py`, `tests/test_api.py -k metamodel` |
| R3-R8, R11 (seed 2) | declaration order, conditional rules, trace parents, markers, TASK tolerance, no aliasing | 01, 02 | serializer unit tests; DSL-vs-API comparison test |
| R12, R14 (seed 3, 4) | get/query/search consistency; non-supporting drivers | 04 | `tests/test_api.py` location tests |
| R13 | per-terminator matrix, CRLF, ipynb `loc_cell` regression | 03, 04 | `tests/test_markdown_content_end.py`, `tests/test_ipynb_extractor.py` |
| R15 | capability contract change | 04, 05 | updated capability tests; CHANGELOG note |
| R16 | write seam and diagnostics unchanged | 03 | existing suite plus write-seam regression |
| R17 (seed 5) | docs and changelog | 05 | doc review; snippets run manually |
| R18 (seed 6) | tests for both features | 01-04 | `uv run pytest tests -q` |

## Shared Test and Demo Setup
- Run commands with `uv run`. Fixture: `example/obsidian-driver` (`EXAMPLE_CONFIG`, `_facade_session()`, `_copy_example_project()` in `tests/test_api.py`). Multi-artifact markdown format: `[SYS]` text lines, `[id] <ID>`, optional ```yaml fenced block with `attrs:`.
- Use `Options(no_git=True)` in tests.

## Integration Checkpoint
1. `uv run ruff check src tests`
2. `uv run pytest tests -q`
3. Re-run the probe from the spec Background and confirm blank-line and heading-terminated artifacts now report the inclusive end via `session.get(...).location`.

## Open Questions
- None
