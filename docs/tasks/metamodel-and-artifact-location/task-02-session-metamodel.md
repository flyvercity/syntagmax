---
generated-by: "Split Tasks"
source: docs/specs/metamodel-and-artifact-location.md
generated-at: 2026-12-25T11:30:00+02:00
inputs-ready: false
completed: false
status: not-started
---

# Task 02: `Session.metamodel()`

- [ ] **Completion**
- **Source spec**: `docs/specs/metamodel-and-artifact-location.md`
- **Depends on**: `task-01-metamodel-serializer.md`
- **Blocks**: `task-05-docs-and-checks.md`
- **Parallelism**: `Run sequentially after task 01; safe with tasks 03 and 04 except for shared edits to src/syntagmax/api.py and tests/test_api.py (see summary)`

## Objective
Expose the serializer through the public facade as a read-only, lock-free method and cover it with API-level acceptance tests.

## Scope & Traceability
- **Requirements / acceptance criteria**: R1, R2, R9, R10; seed criteria 1 and 2.
- **Testing & risk strategy items**: API acceptance on `example/obsidian-driver`; TASK type in fixture; marker values.
- **Out of scope**: serializer internals (task 01), documentation (task 05).

## Implementation Guidance
- **Files to create or modify**:
  - `src/syntagmax/api.py`: import `metamodel_to_dict` from `syntagmax.metamodel`; add `def metamodel(self) -> dict` to `Session` in the "Read methods" area (after `search`). Docstring states: read-only, no extraction, no lock, fresh dict, `schema_version`. Body: `return metamodel_to_dict(self._config.metamodel, self._config.input_records())`.
  - `tests/test_api.py`: add tests below.
- **Data/API behaviour**: `FatalError`/`RMSException` contract is unaffected (the method does not raise on a loaded config).
- **Established patterns to follow**: `_facade_session()` and `EXAMPLE_PROJECT` helpers in `tests/test_api.py`.
- **Constraints**: do not call `self._load()`; do not take `self._lock`.

## Verification Requirements
- **Automated tests** (`tests/test_api.py`):
  - `test_metamodel_is_json_serializable`: `json.dumps(session.metamodel())` on the example project.
  - `test_metamodel_matches_project_syntagmax`: parse `example/obsidian-driver/.syntagmax/project.syntagmax` with `load_metamodel` and assert, for every declared type and attribute, that name order, `type`, `mandatory` and enum `values` match the API output; assert the set of types equals the DSL types plus `TASK`; assert `TASK.status.values == ['open', 'closed']`.
  - `test_metamodel_markers`: `SYS` and `REQ` have the example's obsidian marker (`SYS`, `REQ`); a type with no obsidian record has `None`.
  - `test_metamodel_does_not_load_artifacts`: after opening, `session._cache is None` still holds after `metamodel()`.
  - `test_metamodel_returns_fresh_dict`: mutate result, call again, compare equal to a first deep copy.
  - `test_metamodel_without_metamodel_file`: copy the example project (`_copy_example_project`), remove the `[metamodel]` section from its `config.toml` (read the file, drop that section), open, assert `{'schema_version': 1, 'artifact_types': []}`. If the project cannot open without a metamodel, assert via a `Session` whose `_config.metamodel` is monkeypatched to `None`.
- **Manual / integration checks**: `uv run python -c "import json; from syntagmax import api; s=api.open_project('example/obsidian-driver/.syntagmax/config.toml', options=api.Options(no_git=True)); print(json.dumps(s.metamodel(), indent=1)[:600])"`.
- **Risk coverage**: no extraction side effects; no aliasing; no-metamodel path.
- **Demo command**: `uv run pytest tests/test_api.py -q -k metamodel`
- **Expected result**: tests pass.

## Handoff Notes
Tasks 02 and 04 both edit `tests/test_api.py` and `src/syntagmax/api.py`; whichever runs second must rebase onto the first's edits (append-only changes, no reordering).
