---
generated-by: "Plan Spec"
source: docs/seed/metamodel-date-type.md
generated-at: 2026-11-28T13:30:00Z
status: implemented
critiqued-revision: 081a1a8
---

# Spec: `date` Attribute Type in the Metamodel

## Problem Statement
Metamodel attributes can be `string`, `integer`, `boolean`, `reference` or `enum`. Dates are stored as free strings and cannot be validated.

## Requirements
1. The metamodel DSL accepts `date` as an attribute type, e.g. `attribute due is mandatory date`, including the `multiple` form and conditions, like other types.
2. A string value is valid if it starts with a calendar date in extended form `YYYY-MM-DD` followed only by end of string or a `T`/space time separator (checked by the pattern `\d{4}-\d{2}-\d{2}(?:[T ]|\Z)`, ASCII digits only) and the whole string is accepted by `dateutil.parser.isoparse`, optionally with a time component and timezone (`T` or space separator). Strings without a leading `YYYY-MM-DD` are invalid even if `isoparse` would accept them: year-only or compact forms (`2026`, `20261128`), year-month (`2026-11`), ISO week dates (`2026-W48`) and ordinal dates (`2026-332`). Surrounding whitespace is not stripped.
3. A value that is already a Python `date` or `datetime` is valid. Native `int`, `float` and `bool` values are invalid. Note: the extractors convert YAML values with `str()` before validation (`Extractor._yaml_value_to_str`), so file-based artifacts always reach the validator as strings (`2026-11-28` becomes `'2026-11-28'`, an unquoted `20261128` becomes `'20261128'` and is rejected per requirement 2); native `date`/`datetime` values only arrive from direct or plugin callers.
4. Any other value produces a validation error in the Attribute category with a localized message (en and ru).
5. Validation only: no comparison operators or date-based conditions are added.
6. Existing metamodels behave unchanged.
7. `python-dateutil` is a declared dependency (bounded version) and is included in packaged builds.
8. Every place that lists attribute types (reference docs, `schema` command output, MCP server, Notepad++ syntax file if applicable) mentions `date`.

## Background
- Grammar: `metamodel.lark`, `?type` rule; transformer `DSLTransformer.type_*` in `metamodel.py` return `{'type': ...}` dicts.
- Validation: `analyse.py::ArtifactValidator._check_type` branches on `expected_type` (`integer`, `boolean`, `enum`, ...).
- Localization: `_()` from `syntagmax.i18n`, catalogs under `src/syntagmax/resources/locales/{en,ru}`.
- `python-dateutil` is not in `pyproject.toml` today.

## Proposed Solution
- Grammar: add `"date" -> type_date` alternative.
- Transformer: `type_date` returns `{'type': 'date'}`.
- Validator: new `date` branch in `_check_type`:
  - `datetime.date`/`datetime.datetime` instance → valid (`bool` is not a `date`, so it falls through to the error);
  - `str` matching that pattern and accepted by `isoparse` → valid;
  - anything else (including `int`/`float`/`bool`, or `isoparse` raising `ValueError`) → append a localized error.
- Dependency: add `python-dateutil` (bounded) to `[project].dependencies` in `pyproject.toml`, refresh `uv.lock` (the MSI workflow runs `uv sync --frozen`), and add `"dateutil"` to `[tool.cxfreeze.build_exe].packages` (the frozen package list is explicit).
- Localization: add the new message to the `en`/`ru` `messages.po` catalogs and compile them (`uv run pybabel compile -d src/syntagmax/resources/locales`); the committed `messages.mo` files are what `i18n.py` loads, and `scripts/update-translations.py` does not compile.
- Docs: `docs/reference/metamodel.md` type list and examples; other type lists found by searching for `integer`/`enum` in docs, `schema`, MCP and assets.

```mermaid
flowchart LR
    DSL["metamodel: attribute due is mandatory date"] --> G[metamodel.lark]
    G --> T[DSLTransformer.type_date]
    T --> V[_check_type 'date']
    V -->|date/datetime| OK[valid]
    V -->|str| P[isoparse]
    P -->|ok| OK
    P -->|error| E[Attribute error en/ru]
```

## Testing & Risk Strategy
- Parser: `date` accepted with mandatory/optional/multiple/conditions; an unknown type still errors.
- Validation: `2026-11-28`, `2026-11-28T12:30:00`, `2026-11-28 12:30`, with timezone offset, native `date`/`datetime` valid; `28/11/2026`, `May`, `12:30`, empty string, native integer/bool, `2026`, `20261128`, `2026-11`, `2026-W48`, `2026-332`, leading/trailing whitespace invalid.
- Localization: Russian message produced under `--lang ru`.
- Regression: existing metamodel tests unchanged.
- Localization: the compiled Russian catalog (`messages.mo`) contains the message (checked by the localization test).
- Packaging: dependency installs cleanly; `uv.lock` updated; `dateutil` listed in cx_Freeze packages (verified by reading the build config; the MSI itself is not built locally).
- Risk: `isoparse` rejects values users may expect (`28/11/2026`, `Nov 28`, bare time) and the `YYYY-MM-DD` prefix rule rejects valid-ISO but non-calendar forms (`2026`, `2026-W48`). Mitigation: behaviour documented; revisit if reported (the seed said "as `dateutil.parse` supports", this spec deliberately narrows it, see Resolved Decisions).
- Run `pytest tests`; no errors or warnings.

## Task Outline
1. Grammar and transformer support for `date`.
2. Validation of `date` values, with localized messages (`.po` update and `.mo` compilation).
3. Dependency and packaging (`pyproject.toml` dependency and cx_Freeze package list, `uv.lock`).
4. Documentation and other type listings.
5. Tests.

## Resolved Decisions
- Keyword `date`, no parameters: Q1 `default-applied`.
- `isoparse` instead of lenient `parse`: Q2 `default-applied` (narrows the earlier feedback answer "as `dateutil.parse` supports"; flagged for review).
- Native `date`/`datetime` accepted: Q3 `default-applied`.
- `python-dateutil` bounded dependency: Q4 `default-applied`.
- Update all type lists: Q5 `default-applied`.
- Localized error `Attribute '{attr_name}' value '{val}' is not a valid date`: Q6 `default-applied`.
- Validation only: from seed feedback (Gate Input, question 5).
