---
generated-by: "Split Tasks"
source: docs/specs/metamodel-date-type.md
generated-at: 2026-11-28T14:00:00Z
inputs-ready: false
completed: false
status: not-started
---

# Task 05: Complete test coverage for `date`

- [ ] **Completion**
- **Source spec**: `docs/specs/metamodel-date-type.md`
- **Depends on**: `task-01-grammar-transformer.md`, `task-02-date-validation.md`, `task-03-dependency-packaging.md`
- **Blocks**: `None`
- **Parallelism**: Run sequentially after tasks 01-03 (shares `tests/test_date_type.py`)

## Objective
Cover the full validation matrix, multiple/conditional runtime validation, localization and regression.

## Scope & Traceability
- **Requirements / acceptance criteria**: Req 1-6
- **Testing & risk strategy items**: Validation, localization, regression, `multiple`/conditional (critique E4), packaging read check.
- **Out of scope**: Building the MSI.

## Implementation Guidance
- **Files to create or modify**:
  - `tests/test_date_type.py`: parametrized valid/invalid matrix (see below); `multiple date`: valid list, list with one invalid item (one error), scalar given for `multiple` (existing "must be a list" error); conditional date: `attribute due is mandatory date if active` - missing when anchor true -> error, absent when anchor false -> no error (mirror `tests/test_attribute_presence.py`); localization test using `setup_i18n('ru')` (reset to `en` in a fixture as in `tests/test_i18n.py`) asserting the Russian text; test that `pyproject.toml` lists `python-dateutil` and `"dateutil"` (via `tomllib`).
- **Data/API/UI behaviour**: Valid: `2026-11-28`, `2026-11-28T12:30:00`, `2026-11-28 12:30`, `2026-11-28T12:30:00+03:00`, `2026-11-28T12:30:00Z`, `datetime.date(2026,11,28)`, `datetime.datetime(...)`. Invalid: `28/11/2026`, `May`, `12:30`, ``, `2026`, `20261128`, `2026-11`, `2026-W48`, `2026-332`, `2026-13-45`, ` 2026-11-28`, `2026-11-28 `, `5`, `True`, `1.5`.
- **Established patterns to follow**: `tests/test_custom_boolean.py` harness; `tests/test_i18n.py` fixtures.
- **Constraints and non-goals**: No warnings; no real filesystem outside `tmp_path`.

## Verification Requirements
- **Automated tests**: This task file.
- **Manual / integration checks**: Run the whole suite and ruff; compare with the baseline (12 pre-existing failures in `tests/test_change_baseline.py`, 11 pre-existing ruff errors in other files).
- **Risk coverage**: Everything in the spec Testing & Risk Strategy.
- **Demo command**: `uv run pytest tests -q && uv run ruff check`
- **Expected result**: Only the 12 baseline failures remain; ruff shows no new errors.

## Handoff Notes
Final integration checkpoint is in `summary.md`.
