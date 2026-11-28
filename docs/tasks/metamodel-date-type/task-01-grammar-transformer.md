---
generated-by: "Split Tasks"
source: docs/specs/metamodel-date-type.md
generated-at: 2026-11-28T14:00:00Z
inputs-ready: false
completed: false
status: not-started
---

# Task 01: Grammar and transformer support for `date`

- [ ] **Completion**
- **Source spec**: `docs/specs/metamodel-date-type.md`
- **Depends on**: `None`
- **Blocks**: `task-02-date-validation.md`, `task-05-date-tests.md`
- **Parallelism**: Safe with `task-03-dependency-packaging.md`, `task-04-docs-and-listings.md`

## Objective
Make the metamodel DSL parse `date` as an attribute type and produce `{'type': 'date'}` type info.

## Scope & Traceability
- **Requirements / acceptance criteria**: Req 1, Req 6
- **Testing & risk strategy items**: Parser: `date` accepted with mandatory/optional/multiple/conditions; unknown type still errors; existing metamodels unchanged.
- **Out of scope**: Runtime validation (task 02); `id is date` restriction (open question P3 in the critique, deferred: left syntactically allowed, like the other types).

## Implementation Guidance
- **Files to create or modify**:
  - `src/syntagmax/metamodel.lark`: add `| "date" -> type_date` alternative to the `?type` rule (after `"integer" -> type_integer`).
  - `src/syntagmax/metamodel.py`: add `def type_date(self, _): return {'type': 'date'}` in `DSLTransformer`, next to `type_integer`.
  - `tests/test_date_type.py` (new): parser tests (see below).
- **Data/API/UI behaviour**: `attribute due is mandatory date`, `attribute due is optional multiple date`, and `... date if <bool anchor>` yield rules whose `type_info == {'type': 'date'}` with correct `multiple`/`condition` fields.
- **Established patterns to follow**: `type_integer`/`type_string` in `metamodel.py`; test style of `tests/test_custom_boolean.py` (`load_metamodel(model_file, errors)` with `tmp_path`).
- **Constraints and non-goals**: No parameters for `date`. Do not change other types.

## Verification Requirements
- **Automated tests**: `tests/test_date_type.py`: (a) mandatory date -> type_info `{'type':'date'}`; (b) optional multiple date -> `multiple` True; (c) conditional `attribute due is mandatory date if active` with boolean anchor `active` -> no errors, condition anchor set; (d) `attribute due is mandatory datetime` (unknown type) -> `errors` non-empty. Check how `load_metamodel` reports syntax errors before asserting (it may raise or append).
- **Manual / integration checks**: Run the metamodel DSL through `load_metamodel` as above.
- **Risk coverage**: Unknown-type regression; parse coverage.
- **Demo command**: `uv run pytest tests/test_date_type.py tests/test_metamodel.py -q`
- **Expected result**: All pass; no warnings.

## Handoff Notes
The transformer return shape is the contract for task 02 (`type_info['type'] == 'date'`). Task 05 extends `tests/test_date_type.py`.
