---
generated-by: "Plan Spec"
source: docs/seed/metamodel-date-type.md
generated-at: 2026-11-28T13:30:00Z
status: draft
critiqued-revision:
---

# Spec: `date` Attribute Type in the Metamodel

## Problem Statement
Metamodel attributes can be `string`, `integer`, `boolean`, `reference` or `enum`. Dates are stored as free strings and cannot be validated.

## Requirements
1. The metamodel DSL accepts `date` as an attribute type, e.g. `attribute due is mandatory date`, including the `multiple` form and conditions, like other types.
2. A value is valid if it is an ISO-8601 date (`YYYY-MM-DD`) optionally with a time component, parsed by `dateutil.parser.isoparse`.
3. A value that is already a Python `date` or `datetime` (YAML parses unquoted `2026-11-28` that way) is valid.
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
  - `datetime.date`/`datetime.datetime` instance → valid;
  - otherwise `isoparse(str(val))`; on `ValueError`/`TypeError` append a localized error.
- Dependency: add `python-dateutil` to `pyproject.toml` (and lock file); ensure the MSI build picks it up.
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
- Validation: `2026-11-28`, `2026-11-28T12:30:00`, with timezone offset, native `date`/`datetime` valid; `28/11/2026`, `May`, `12:30`, empty string, integer invalid.
- Localization: Russian message produced under `--lang ru`.
- Regression: existing metamodel tests unchanged.
- Packaging: dependency installs cleanly; MSI workflow includes it (verified by reading the build config; the MSI itself is not built locally).
- Risk: `isoparse` rejects values users expect (`2026-11-28 12:30`). Mitigation: behaviour documented; revisit if reported (the seed said "as `dateutil.parse` supports", this spec deliberately narrows it, see Resolved Decisions).
- Run `pytest tests`; no errors or warnings.

## Task Outline
1. Grammar and transformer support for `date`.
2. Validation of `date` values, with localized messages.
3. Dependency and packaging.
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
