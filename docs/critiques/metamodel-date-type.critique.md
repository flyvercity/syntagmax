---
status: applied
target: ../specs/metamodel-date-type.md
target-revision: 081a1a8
---

# Critique Report: `date` Attribute Type in the Metamodel

- **Target Specification:** [docs/specs/metamodel-date-type.md](../specs/metamodel-date-type.md)
- **Target Revision:** `081a1a8`
- **Date:** 2026-11-28
- **Verdict:** ⚠️ **PROCEED WITH UPDATES**

---

## Executive Summary

The specification in [docs/specs/metamodel-date-type.md](../specs/metamodel-date-type.md) is well-scoped and aligns cleanly with the existing metamodel grammar (`src/syntagmax/metamodel.lark`), transformer (`src/syntagmax/metamodel.py`), and attribute validator (`src/syntagmax/analyse.py`). Grounding the specification against the codebase and `dateutil.parser.isoparse` (v2.9.0.post0) surfaces three must-address gaps and several refinements:

1. **`isoparse` accepts integers and non-calendar ISO-8601 forms, contradicting the test strategy:** Calling `isoparse(str(val))` accepts `2026`, `20261128`, `2026-11`, `2026-W48`, and `2026-332`, which contradicts the Testing & Risk Strategy assertion that integers are invalid (and YAML parses unquoted `2026` / `20261128` as `int`).
2. **cx_Freeze MSI bundling requires explicit package registration:** `pyproject.toml` lists bundled packages explicitly under `[tool.cxfreeze.build_exe].packages`, and `.github/workflows/build-msi.yml` runs `uv sync --frozen --group dev`. Adding `python-dateutil` to `[project].dependencies` alone is insufficient without adding `"dateutil"` to `[tool.cxfreeze.build_exe].packages` and updating `uv.lock`.
3. **Localization `.mo` compilation step is omitted:** `src/syntagmax/i18n.py` loads compiled `messages.mo` files via `gettext.translation`, whereas `scripts/update-translations.py` only runs `pybabel extract` and `pybabel update`. Without `pybabel compile`, `--lang ru` will silently fall back to English.

Resolving these before task splitting will prevent validation surprises, broken Windows MSI builds, and missing Russian translations.

---

## Product Lens Findings

### 1a. Problem Validation
- The problem statement is clear and grounded in metamodel validation needs. Keeping the scope to validation only (no date comparison operators or date-based conditions) is an appropriate MVP boundary.
- **P3 (🤔 Question / Grammar Scope):** In `src/syntagmax/metamodel.lark`, the `?type` rule is shared by both `attribute <name> is ... <type>` and `id is <type> ["as" schema_value]`. Adding `"date" -> type_date` to `?type` makes `id is date` syntactically valid, and `ArtifactValidator._check_attribute_requirements` will run `_check_type` on `artifact.fields['id']`.
  - **Suggestion:** Confirm with stakeholders whether `id is date` should be allowed or explicitly rejected in `src/syntagmax/metamodel.py::validate_metamodel`.

### 1d. Edge Cases & User Experience
- **P1 (🎯 Must-Address / Input Contract):** Requirement 2 specifies validation via `dateutil.parser.isoparse`, while the Testing & Risk Strategy states that `integer` is invalid. Empirical verification against `dateutil.parser.isoparse` (2.9.0.post0) shows:
  - Accepted: `'2026-11-28'`, `'20261128'`, `'2026-W48'`, `'2026-W48-6'`, `'2026-332'`, `'2026-11'`, `'2026'`, `'2026-11-28 12:30:00'`, `'2026-11-28T12:30:00Z'`, `'2026-11-28T12:30:00+02:00'`.
  - Rejected: `'12:30'`, `'12:30:00'` (bare times), `'2026-11-28 '`, `' 2026-11-28'` (leading/trailing whitespace), `'28/11/2026'`, `'May'`, `''`, `'True'`, `'False'`.
  Because `str(2026)` is `'2026'` and `str(20261128)` is `'20261128'`, `isoparse(str(val))` accepts 4-digit and 8-digit integers as valid dates. Additionally, YAML `safe_load` parses unquoted `2026` or `20261128` as Python `int`, which `Extractor._yaml_value_to_str` converts to `'2026'` / `'20261128'`.
  - **Suggestion:** Clarify Requirement 2 and Testing & Risk Strategy: either explicitly reject `int`/`float` and require `YYYY-MM-DD` (e.g. a `YYYY-MM-DD` prefix/format check alongside `isoparse`), or update the spec and test expectations to document which ISO-8601 forms (`2026`, `20261128`, `2026-W48`) are intentionally accepted. Also decide whether surrounding whitespace should be stripped before parsing.

- **P2 (💡 Recommendation / Documentation & Type Listings):** Requirement 8 lists `reference docs, schema command output, MCP server, Notepad++ syntax file if applicable`, and Proposed Solution names `docs/reference/metamodel.md`. Inspection of the codebase shows:
  - `src/syntagmax/cli_tools.py` (`schema publish`, `schema config`) and `src/syntagmax/mcp/server.py` do **not** list metamodel attribute types.
  - [docs/reference/internal.md](../reference/internal.md) contains a `Supported Attribute Types` table that **does** list all metamodel types and is missing from the spec.
  - [README.md](../../README.md) contains a `Metamodel DSL` section; project conventions require updating both `README.md` and relevant `docs/reference/` pages.
  - [assets/notepadplusplus/syntagmax.xml](../../assets/notepadplusplus/syntagmax.xml) lists `string integer boolean reference enum` in `Words3`.
  - **Suggestion:** Update Requirement 8 and Proposed Solution to target [docs/reference/metamodel.md](../reference/metamodel.md), [docs/reference/internal.md](../reference/internal.md), [README.md](../../README.md), and [assets/notepadplusplus/syntagmax.xml](../../assets/notepadplusplus/syntagmax.xml), and remove the non-existent `schema`/`mcp` type-list assumptions.

---

## Engineering Lens Findings

### 2a. Architecture Soundness
- **E3 (💡 Recommendation / Extractor–Validator Data Flow):** In `src/syntagmax/extractors/markdown.py`, `src/syntagmax/extractors/simple_markdown.py`, and `src/syntagmax/extractors/sidecar.py`, YAML-parsed values are passed through `Extractor._yaml_value_to_str` (`src/syntagmax/extractors/extractor.py`), which converts `datetime.date` and `datetime.datetime` objects via `str(value)` (e.g. `'2026-11-28'` or `'2026-11-28 12:30:00'`) before `ArtifactValidator._check_type` inspects them. Native `datetime.date`/`datetime.datetime` instances therefore reach `_check_type` mainly via direct `Artifact` construction or custom extractors/plugins. Note also that `bool` is a subclass of `int` (not `datetime.date`), so `isinstance(True, datetime.date)` is `False` and `isoparse(str(True))` raises `ValueError`.
  - **Suggestion:** Document this extractor conversion behaviour in Background, and ensure `_check_type` checks `isinstance(val, datetime.date)` (which covers both `date` and `datetime`) and validates `str` values explicitly if raw `int`/`float` are to be rejected.

- **E4 (💡 Recommendation / `multiple` and `condition` Interplay):** Requirement 1 covers `multiple` and conditions, and Testing & Risk Strategy mentions parser tests, but runtime validation of `multiple date` and conditional `date` is not covered in Testing & Risk Strategy. In `src/syntagmax/analyse.py::_check_rule`, `multiple=True` requires a `list` and runs `_check_type` on each element (missing optional `multiple` attributes default to `[]` in `src/syntagmax/artifact.py`). Conditional rules (`if <anchor>` / `if not <anchor>`) require `<anchor>` to be a non-conditional `boolean` per `src/syntagmax/metamodel.py::validate_metamodel`.
  - **Suggestion:** Add runtime validation cases to Testing & Risk Strategy for `multiple date` (valid list, list with an invalid item, scalar given for `multiple`) and conditional `date` (mandatory when anchor is true, omitted when anchor is false).

### 2g. Dependencies & Integration Risks
- **E1 (🎯 Must-Address / MSI Packaging via cx_Freeze):** `pyproject.toml` declares explicit frozen packages under `[tool.cxfreeze.build_exe].packages` (`syntagmax`, `babel`, `click`, ..., `lark`), and `.github/workflows/build-msi.yml` executes `uv sync --frozen --group dev` followed by `uv run cxfreeze bdist_msi`. Adding `python-dateutil` to `[project].dependencies` without adding `"dateutil"` to `[tool.cxfreeze.build_exe].packages` risks omitting `dateutil` from the built MSI executable.
  - **Suggestion:** Update Proposed Solution and Task Outline 3 to explicitly require adding `"dateutil"` to `[tool.cxfreeze.build_exe].packages` in `pyproject.toml`, alongside adding `python-dateutil` (bounded) to `[project].dependencies` and updating `uv.lock`.

- **E2 (🎯 Must-Address / Localization Catalog Compilation):** `src/syntagmax/i18n.py` loads `src/syntagmax/resources/locales/{lang}/LC_MESSAGES/messages.mo` via `gettext.translation`. However, `scripts/update-translations.py` only runs `pybabel extract` and `pybabel update` (updating `.pot` and `.po` files) and does **not** compile `.mo` files. `.gitignore` explicitly un-ignores `!src/syntagmax/resources/locales/**/*.mo` so compiled catalogs are committed.
  - **Suggestion:** Specify in Proposed Solution and Task Outline 2 that `messages.po` (en/ru) must be updated and compiled with `uv run pybabel compile -d src/syntagmax/resources/locales` so the committed `messages.mo` contains the Russian translation.

---

## Cross-Lens Insights

- **X1 (Both / 🎯 Must-Address — `isoparse` Integer & ISO-Variant Behaviour vs User Expectations):** Converges **P1** and **E3**. Calling `isoparse(str(val))` accepts `2026` and `20261128` (including unquoted YAML integers coerced to strings by `Extractor._yaml_value_to_str`), directly contradicting the Testing & Risk Strategy statement that integers are invalid. Clarifying the accepted format rules (and adding an integer/format guard if `YYYY-MM-DD` is intended) resolves both user-facing ambiguity and test-contract inconsistency before implementation.

---

## Findings Summary Table

| ID | Lens | Severity | Category | Finding | Suggestion |
|----|------|----------|----------|---------|------------|
| P1 | Product | 🎯 | Edge Cases & UX | `isoparse(str(val))` accepts integers (`2026`, `20261128`) and non-calendar ISO forms (`2026-W48`, `2026-332`), contradicting Testing & Risk Strategy ("integer invalid"); rejects trailing/leading spaces and bare times | Align Requirement 2 and Testing & Risk Strategy: guard against `int`/`float` and/or enforce `YYYY-MM-DD` structure if strict calendar dates are intended; decide on `.strip()` |
| E1 | Engineering | 🎯 | Dependencies & Packaging | `pyproject.toml` `[tool.cxfreeze.build_exe].packages` explicitly lists bundled packages; `uv.lock` is required by `uv sync --frozen` in `.github/workflows/build-msi.yml` | Explicitly require adding `"dateutil"` to `[tool.cxfreeze.build_exe].packages`, `python-dateutil` to `[project].dependencies`, and updating `uv.lock` |
| E2 | Engineering | 🎯 | Localization Workflow | `src/syntagmax/i18n.py` reads compiled `messages.mo`, but `scripts/update-translations.py` only runs `extract` and `update` (not `compile`) | Require running `uv run pybabel compile -d src/syntagmax/resources/locales` and committing updated `.mo` files |
| X1 | Both | 🎯 | Input Contract × Coercion | Converges P1 and E3: YAML unquoted `2026` / `20261128` becomes `int` → `str` via `_yaml_value_to_str` → accepted by `isoparse` | Define explicit validation rules for YAML-coerced integers and non-`YYYY-MM-DD` ISO strings before task splitting |
| P2 | Product | 💡 | Documentation | `schema` CLI and MCP server do not list attribute types; `docs/reference/internal.md` and `README.md` do, alongside `docs/reference/metamodel.md` and `assets/notepadplusplus/syntagmax.xml` | Update Requirement 8 and Proposed Solution to target `docs/reference/metamodel.md`, `docs/reference/internal.md`, `README.md`, and `assets/notepadplusplus/syntagmax.xml` |
| E3 | Engineering | 💡 | Architecture Soundness | Extractors convert YAML `date`/`datetime` via `_yaml_value_to_str` before `_check_type` runs; `bool` is not a `date` subclass and fails `isoparse` | Document extractor-to-validator flow in Background and verify `isinstance(val, datetime.date)` handling for direct/plugin callers |
| E4 | Engineering | 💡 | Testing Strategy | Runtime validation of `multiple date` and conditional `date` (`if`/`if not`) is absent from Testing & Risk Strategy | Add `multiple date` (valid list, invalid element, non-list) and conditional `date` cases to Testing & Risk Strategy |
| P3 | Product | 🤔 | Grammar Scope | Adding `date` to `?type` in `metamodel.lark` makes `id is date` syntactically valid | Confirm whether `id is date` should be allowed or rejected in `validate_metamodel` |

---

**Remediation (Autoflow `--auto`):** only 🎯 Must-Address findings (P1, E1, E2, X1) were applied to the spec. 💡 Recommendations (P2, E3, E4) and 🤔 Question (P3) are retained for human review.

Note: the report's assertion that `'2026-11-28 12:30'` is rejected is not applicable; `isoparse` accepts a space separator, and the spec was corrected accordingly.
