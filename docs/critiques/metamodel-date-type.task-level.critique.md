---
status: applied
target: ../specs/metamodel-date-type.md
target-revision: a77c5dd
---

# Task-Level Critique Report: `date` Attribute Type in the Metamodel

- **Target Specification:** [docs/specs/metamodel-date-type.md](../specs/metamodel-date-type.md)
- **Target Task Directory:** [docs/tasks/metamodel-date-type/](../tasks/metamodel-date-type/summary.md)
- **Target Revision:** `a77c5dd`
- **Pass:** Second critique pass (`--task-level`)
- **Date:** 2026-11-28
- **Verdict:** ⚠️ **PROCEED WITH UPDATES** *(0 Must-Address blockers; 5 Recommendations to tighten task-level readiness)*

---

## Executive Summary

The specification ([docs/specs/metamodel-date-type.md](../specs/metamodel-date-type.md)) and its five split tasks ([docs/tasks/metamodel-date-type/](../tasks/metamodel-date-type/summary.md)) are implementation-ready, traceable, and accurately grounded in the codebase. All eight specification requirements and all Testing & Risk Strategy items map to concrete tasks and verification evidence. The parallel group `{01, 03, 04}` touches disjoint files, sequential dependencies (`01 -> 02 -> 05`, `03 -> 05`) prevent shared-file conflicts on `tests/test_date_type.py`, and the documented test/lint baselines (`12` failures in `tests/test_change_baseline.py` out of `1212` tests; `11` pre-existing `ruff` errors) match direct observation in this environment.

No 🎯 **Must-Address** blockers were found. Five 💡 **Recommendations** are raised below to resolve minor internal inconsistencies and sharpen test/documentation alignment in the task files before implementation.

---

## Product Lens Findings

### 1d. Edge Cases & User Experience
- **P1 (💡 Recommendation / `task-04-docs-and-listings.md` — Documentation Scope & `README.md` Example Sync):**
  - **Association:** [task-04-docs-and-listings.md](../tasks/metamodel-date-type/task-04-docs-and-listings.md) (`Implementation Guidance`), [docs/specs/metamodel-date-type.md](../specs/metamodel-date-type.md) (`Requirement 8`), [README.md](../../README.md) (`Metamodel DSL`, lines 216–226), and [docs/reference/metamodel.md](../reference/metamodel.md) (`Example`, lines 9–17).
  - **Finding:** `task-04-docs-and-listings.md` proposes adding a `date` attribute (e.g., `attribute due is optional date`) to the example block in `docs/reference/metamodel.md`, while leaving `README.md` unchanged because `README.md` does not enumerate types in prose. However, `README.md` (lines 216–226) contains the exact same `artifact REQ:` example block as `docs/reference/metamodel.md` (lines 9–17). Updating one example without the other creates documentation drift. (Separately, Spec Requirement 8 still mentions `schema command output` and `MCP server` because Pass 1 `P2` was a 💡 Recommendation not auto-applied to the spec; `task-04` already handles this accurately under `Out of scope`.)
  - **Suggestion:** In `task-04-docs-and-listings.md`, either add `attribute due is optional date` to both `docs/reference/metamodel.md` and `README.md` examples, or keep both examples identical and document `date` in the `Types:` list of `docs/reference/metamodel.md` only.

---

## Engineering Lens Findings

### 2a. Architecture Soundness & Implementation Readiness
- **E1 (💡 Recommendation / `task-01-grammar-transformer.md` — `load_metamodel` Error Contract):**
  - **Association:** [task-01-grammar-transformer.md](../tasks/metamodel-date-type/task-01-grammar-transformer.md) (`Verification Requirements`) and `src/syntagmax/metamodel.py` (`load_metamodel`, lines 201–205).
  - **Finding:** `task-01-grammar-transformer.md` states: *"Check how `load_metamodel` reports syntax errors before asserting (it may raise or append)."* Inspection of `src/syntagmax/metamodel.py` (lines 201–205) confirms that `load_metamodel` **both** appends `'Error loading metamodel: ...'` to `errors` **and** raises `FatalError(errors)`. Leaving this unspecified in the task invites an uncaught `FatalError` if the test calls `load_metamodel(model_file, errors)` without `pytest.raises(FatalError)`.
  - **Suggestion:** Update `task-01-grammar-transformer.md` `Verification Requirements` to specify `with pytest.raises(FatalError): load_metamodel(model_file, errors)` followed by `assert errors`.

- **E2 (💡 Recommendation / `task-02-date-validation.md` — `OverflowError` Handling & `isoparse` Separator Quirk):**
  - **Association:** [task-02-date-validation.md](../tasks/metamodel-date-type/task-02-date-validation.md) (`Implementation Guidance` & `Constraints and non-goals`), [docs/specs/metamodel-date-type.md](../specs/metamodel-date-type.md) (`Requirement 2`), and `src/syntagmax/analyse.py` (`ArtifactValidator._check_type`, lines 210–290).
  - **Finding:** Two minor points in `task-02-date-validation.md`:
    1. `Implementation Guidance` specifies `catching ValueError`, whereas `Constraints and non-goals` specifies `Catch only ValueError (and OverflowError, which isoparse can raise) from isoparse`. These two lines should match.
    2. Empirical checks against `dateutil.parser.isoparse` (v2.9.0.post0) show that `_DATE_PREFIX = re.compile(r'^\d{4}-\d{2}-\d{2}')` followed by `isoparse(val)` accepts any single character as the date–time separator (e.g. `'2026-11-28_12:30:00'` and `'2026-11-28x12:30:00'` both parse as `datetime.datetime(2026, 11, 28, 12, 30)`), whereas Requirement 2 describes `T` or space separators.
  - **Suggestion:** Update `task-02-date-validation.md` `Implementation Guidance` to catch `(ValueError, OverflowError)`. Optionally restrict the character immediately after `YYYY-MM-DD` (when the string is longer than 10 characters) to `{'T', 't', ' '}`—or explicitly note this `isoparse` behaviour as accepted.

### 2e. Testing & Verification Readiness
- **E3 (💡 Recommendation / `task-05-date-tests.md` — Wrong Reference Test File for Conditional Validation):**
  - **Association:** [task-05-date-tests.md](../tasks/metamodel-date-type/task-05-date-tests.md) (`Implementation Guidance`), `tests/test_attribute_presence.py`, and `tests/test_custom_boolean.py` (`test_custom_boolean_condition`, lines 71–116).
  - **Finding:** `task-05-date-tests.md` instructs the implementer to *"mirror `tests/test_attribute_presence.py`"* for conditional `date` validation (`attribute due is mandatory date if active`). However, `tests/test_attribute_presence.py` tests the publishing pipeline (`is_attribute_mandatory`, `should_render_attribute`, `render_block`), not `ArtifactValidator`. Runtime conditional attribute validation is tested in `tests/test_custom_boolean.py::test_custom_boolean_condition`.
  - **Suggestion:** Update `task-05-date-tests.md` to reference `tests/test_custom_boolean.py::test_custom_boolean_condition`, and include the case where `due` is **present** when `active` is false (producing `"Attribute 'due' is not allowed"`).

- **E4 (💡 Recommendation / `task-05-date-tests.md` — `None` Value Edge Case):**
  - **Association:** [task-05-date-tests.md](../tasks/metamodel-date-type/task-05-date-tests.md) (`Data/API/UI behaviour`) and `src/syntagmax/analyse.py` (`ArtifactValidator._check_attribute_requirements` & `_check_type`, lines 177–211).
  - **Finding:** `task-05-date-tests.md` lists `''`, `5`, `True`, `1.5` in the invalid-value matrix, but omits `None` (which occurs when a YAML attribute key is present with an empty value, or via direct `Artifact` construction). In `analyse.py` (line 177), `attr_name in fields` is `True` when `fields['due'] is None`, so `None` reaches `_check_type` and should produce a `CAT_ATTRIBUTE` error.
  - **Suggestion:** Add `None` to the invalid-value matrix in `task-05-date-tests.md`.

### 2g. Orchestration, Traceability & Packaging Readiness (Verified Clean)
- **Traceability:** Every requirement (`Req 1`–`Req 8`) and Testing & Risk Strategy item in [docs/specs/metamodel-date-type.md](../specs/metamodel-date-type.md) maps to a task in [summary.md](../tasks/metamodel-date-type/summary.md) with concrete verification commands.
- **Packaging & Translations:** `uv.lock` already resolves `python-dateutil==2.9.0.post0` transitively (lines 1260–1265), so adding `"python-dateutil>=2.9.0,<3"` and `"dateutil"` to `pyproject.toml` (`[project].dependencies` and `[tool.cxfreeze.build_exe].packages`) aligns with `.github/workflows/build-msi.yml` (`uv sync --frozen --group dev`). `scripts/update-translations.py` does not run `pybabel compile`, and `task-02-date-validation.md` explicitly includes `uv run pybabel compile -d src/syntagmax/resources/locales` and committing the compiled `.mo` files.
- **Parallelism & Sequencing:** `{01, 03, 04}` operate on disjoint file sets (`metamodel.lark`/`metamodel.py`/`test_date_type.py` vs. `pyproject.toml`/`uv.lock` vs. `docs/reference/`/`syntagmax.xml`). Sequential constraints `01 -> 02 -> 05` and `03 -> 05` prevent conflicts on `tests/test_date_type.py`.

---

## Cross-Lens Insights

- **X1 (None):** No transversal product–engineering blockers remain after Pass 1 remediation. The deferred open question (`id is date`, Pass 1 `P3`) is explicitly recorded in [summary.md](../tasks/metamodel-date-type/summary.md) and scoped in [task-01-grammar-transformer.md](../tasks/metamodel-date-type/task-01-grammar-transformer.md).

---

## Findings Summary Table

| ID | Lens | Severity | Category | Finding | Suggestion |
|----|------|----------|----------|---------|------------|
| P1 | Product | 💡 | Documentation (`task-04`) | `docs/reference/metamodel.md` and `README.md` share an identical `artifact REQ:` example block; updating only one creates drift | Keep both example blocks in sync (or document `date` in `docs/reference/metamodel.md` `Types:` list only) |
| E1 | Engineering | 💡 | Implementation Readiness (`task-01`) | `task-01` leaves `load_metamodel` syntax-error behaviour open ("may raise or append"); `metamodel.py` both appends to `errors` and raises `FatalError` | Specify `with pytest.raises(FatalError): load_metamodel(model_file, errors)` and `assert errors` in `task-01` |
| E2 | Engineering | 💡 | Implementation Readiness (`task-02`) | `task-02` catches only `ValueError` in `Implementation Guidance` vs. `ValueError`/`OverflowError` in `Constraints`; `isoparse` also accepts arbitrary single-char separators (`_`, `x`) after `YYYY-MM-DD` | Catch `(ValueError, OverflowError)` consistently in `task-02`; optionally restrict post-date separator to `T`/`t`/` ` |
| E3 | Engineering | 💡 | Verification Readiness (`task-05`) | `task-05` references `tests/test_attribute_presence.py` (publishing tests) for conditional validation instead of `tests/test_custom_boolean.py` | Mirror `tests/test_custom_boolean.py::test_custom_boolean_condition`, including present-when-anchor-false error check |
| E4 | Engineering | 💡 | Verification Readiness (`task-05`) | `None` is absent from `task-05`'s invalid-value matrix even though `fields['due'] = None` reaches `_check_type` | Add `None` to the parametrized invalid-value matrix in `task-05` |

---

## Verdict

⚠️ **PROCEED WITH UPDATES**

There are **no 🎯 Must-Address blockers**. Addressing the five 💡 **Recommendations** in `task-01`, `task-02`, `task-04`, and `task-05` will tighten test accuracy and documentation consistency, and implementation may proceed immediately.


---

**Remediation (Autoflow `--task-level --auto`):** no 🎯 Must-Address findings; no task or spec changes applied. 💡 Recommendations (P1, E1-E4) are retained for human review; the implementer may still adopt E1-E4 as they are low-cost.
