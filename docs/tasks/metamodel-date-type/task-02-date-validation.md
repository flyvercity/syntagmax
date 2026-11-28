---
generated-by: "Split Tasks"
source: docs/specs/metamodel-date-type.md
generated-at: 2026-11-28T14:00:00Z
inputs-ready: false
completed: false
status: not-started
---

# Task 02: Validation of `date` values with localized messages

- [ ] **Completion**
- **Source spec**: `docs/specs/metamodel-date-type.md`
- **Depends on**: `task-01-grammar-transformer.md`
- **Blocks**: `task-05-date-tests.md`
- **Parallelism**: Run sequentially because it needs the `date` type to parse (task 01) and shares `tests/test_date_type.py` with task 05

## Objective
Add the `date` branch to `ArtifactValidator._check_type` and the localized (en/ru) error message, including the compiled catalog.

## Scope & Traceability
- **Requirements / acceptance criteria**: Req 2, 3, 4, 5
- **Testing & risk strategy items**: Validation matrix; localization (Russian under `--lang ru`); `bool` not a date; no new warnings.
- **Out of scope**: Comparison operators or date-based conditions; stripping whitespace; changing extractors.

## Implementation Guidance
- **Files to create or modify**:
  - `src/syntagmax/analyse.py`: import `datetime` and `from dateutil.parser import isoparse`; add module-level `_DATE_PREFIX = re.compile(r'^\d{4}-\d{2}-\d{2}')` (add `import re` if absent). In `_check_type` add `elif expected_type == 'date':` branch **after** `enum` (before `reference`): return if `isinstance(val, datetime.date)` (covers `datetime`; `bool`/`int` are not dates); if `isinstance(val, str) and _DATE_PREFIX.match(val)`: try `isoparse(val)` and return on success, catching `ValueError`; otherwise append `self._make_error(artifact, _("Attribute '{attr_name}' value '{val}' is not a valid date").format(attr_name=attr_name, val=val), CAT_ATTRIBUTE)`.
  - `src/syntagmax/resources/locales/ru/LC_MESSAGES/messages.po` (and `en`): add the msgid; ru msgstr `Значение '{val}' атрибута '{attr_name}' не является допустимой датой`. Prefer `uv run python scripts/update-translations.py` to extract/merge (check the diff is limited to the new message and line-number comments; if it churns unrelated entries, edit `.po` by hand instead), then `uv run pybabel compile -d src/syntagmax/resources/locales` and commit both `.mo` files.
- **Data/API/UI behaviour**: Valid: `date`/`datetime` instances; strings with a `YYYY-MM-DD` prefix accepted entirely by `isoparse` (`2026-11-28`, `2026-11-28T12:30:00`, `2026-11-28 12:30`, with `Z`/`+03:00`). Invalid (error in Attribute category): everything else, incl. `2026`, `20261128`, `2026-11`, `2026-W48`, `2026-332`, `28/11/2026`, `May`, `12:30`, `` (empty), whitespace-padded, native `int`/`float`/`bool`, `2026-13-45` (prefix matches, isoparse raises). `multiple date` goes through the existing per-item loop.
- **Established patterns to follow**: Existing `_check_type` branches; `tests/test_custom_boolean.py` (validation harness: `ArtifactValidator`, `Artifact(None)`, `art.fields`); i18n via `_` from `syntagmax.i18n`.
- **Constraints and non-goals**: Keep the hot path cheap: native-type checks first. Catch only `ValueError` (and `OverflowError`, which `isoparse` can raise) from `isoparse`.

## Verification Requirements
- **Automated tests**: Extend `tests/test_date_type.py` with a smoke test now (valid `2026-11-28`, invalid `May`); the full matrix is task 05. Existing `tests/test_i18n.py` must still pass (it may check catalog structure).
- **Manual / integration checks**: Run `uv run syntagmax --lang ru analyze` style check is optional; the automated Russian test in task 05 is authoritative.
- **Risk coverage**: Strictness risk (isoparse variants); localization `.mo` omission risk.
- **Demo command**: `uv run pytest tests/test_date_type.py tests/test_i18n.py tests/test_custom_boolean.py -q`
- **Expected result**: All pass; the date smoke test shows a CAT_ATTRIBUTE error for `May`.

## Handoff Notes
Task 05 relies on: error message text `Attribute '{attr_name}' value '{val}' is not a valid date`; category `CAT_ATTRIBUTE`. `python-dateutil` is already installed transitively; task 03 declares it explicitly.
