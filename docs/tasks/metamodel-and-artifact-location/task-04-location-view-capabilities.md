---
generated-by: "Split Tasks"
source: docs/specs/metamodel-and-artifact-location.md
generated-at: 2026-12-25T11:30:00+02:00
inputs-ready: false
completed: false
status: not-started
---

# Task 04: Location in views and the `'location'` capability

- [ ] **Completion**
- **Source spec**: `docs/specs/metamodel-and-artifact-location.md`
- **Depends on**: `task-03-inclusive-end-line.md`
- **Blocks**: `task-05-docs-and-checks.md`
- **Parallelism**: `Run sequentially after task 03; shares src/syntagmax/api.py and tests/test_api.py with task 02 (append-only edits)`

## Objective
Add `ArtifactView.location`, populate it in `_to_view` for supporting drivers, and report `'location'` from `Session.capabilities()`.

## Scope & Traceability
- **Requirements / acceptance criteria**: R12, R14, R15, R16; seed criteria 3 and 4.
- **Testing & risk strategy items**: get/query/search consistency; non-supporting drivers; capability tests updated; plugin-driver default.
- **Out of scope**: columns; location for ipynb/simple-markdown/sidecar.

## Implementation Guidance
- **Files to create or modify**:
  - `src/syntagmax/extractors/extractor.py`: add `LOCATION_SUPPORT: bool = False` next to `WRITE_CAPABILITIES`, with a comment.
  - `src/syntagmax/extractors/obsidian.py` and `src/syntagmax/extractors/text.py`: set `LOCATION_SUPPORT = True`.
  - `src/syntagmax/api.py`: add `location: dict[str, object] | None = None` after `body` in `ArtifactView` with a docstring comment (keys, inclusive 1-based, `None` when unavailable). Add a private helper `Session._location_of(artifact) -> dict | None`: return `None` unless `type(artifact.location) is LineLocation`; resolve the extractor class via `get_extractor_class(artifact.driver, artifact.record.name if artifact.record else artifact.driver)` (same call style as `capabilities`; wrap in a small per-`Session` dict cache keyed by driver name, populated under no lock because values are idempotent) and return `None` if `not cls.LOCATION_SUPPORT`; else `{'file': loc.loc_file, 'start_line': loc.loc_lines[0], 'end_line': loc.content_end if loc.content_end is not None else loc.loc_lines[1]}`. Call it from `_to_view`. Update `capabilities()` to return `set(cls.WRITE_CAPABILITIES) | ({'location'} if cls.LOCATION_SUPPORT else set())` and update its docstring.
  - `tests/test_api.py`: update `test_capabilities_obsidian_and_non_obsidian` and `test_capabilities_accepts_input_record` to `{'edit','create','delete','location'}` for obsidian and `{'location'}` for text; add the new tests.
- **Data/API behaviour**: `get`, `query`, `search` share `_to_view`, so all three return `location`. `file` equals `Artifact.location.loc_file` (base-dir-relative POSIX).
- **Established patterns to follow**: the `body` field addition on `ArtifactView`.
- **Constraints**: `loc_lines` and diagnostics formatting unchanged.

## Verification Requirements
- **Automated tests** (`tests/test_api.py`):
  - multi-artifact file: copy the example project, add a `REQ/multi.md` (or `SYS/`) file with artifacts of each terminator kind, open with `Options(no_git=True)`, and assert `get(aid).location == {'file': 'REQ/multi.md', 'start_line': a, 'end_line': b}` per artifact; `query(atype=...)` and `search(aid)` return equal `location`.
  - `get('REQ-001').location['file'] == 'REQ/REQ-001.md'` with start line 9 and an end line equal to the YAML closing fence line (read the file to compute it).
  - text driver artifact (`SRC-001`) returns `{'file': 'src/telemetry.py', 'start_line': 1, 'end_line': 11}`.
  - sidecar artifact (`SYS-004`) has `location is None`.
  - simple-markdown: use `example/simple-markdown-demo` (check its config path) and assert `None` for one artifact; ipynb: build via the existing ipynb test helper in `tests/test_ipynb_extractor.py` or assert via `Session._location_of` with a `NotebookLocation` artifact stub.
  - `session.capabilities('sidecar') == set()`; `'location' not in session.capabilities('ipynb')`.
  - unknown/plugin-style extractor subclass with default `LOCATION_SUPPORT` yields `None` (monkeypatch a stub artifact whose driver maps to such a class if feasible; otherwise assert the class default `Extractor.LOCATION_SUPPORT is False`).
  - `ArtifactView(...)` can still be constructed without `location`.
- **Manual / integration checks**: print `session.get('REQ-001')` and open the file at the reported lines.
- **Risk coverage**: capability contract change, plugin drivers, notebook cell-relative lines.
- **Demo command**: `uv run pytest tests/test_api.py -q`
- **Expected result**: all pass, including the updated capability assertions.

## Handoff Notes
The `'location'` token is a visible contract change; task 05 documents it in the doc and CHANGELOG.
