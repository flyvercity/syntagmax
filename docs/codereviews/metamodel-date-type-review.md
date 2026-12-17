# Commit Review: `6eceaa0` — `feat: implement metamodel-date-type`

**Reviewed**: 2026-11-28
**Author**: Boris Resnick <boris@flyver.city>
**Commit**: `6eceaa0` (branch `multiple-vg-issues`)
**Spec / Tasks**: `docs/specs/metamodel-date-type.md`, `docs/tasks/metamodel-date-type/`
**Decision**: **APPROVE** with comments

## QA & Verification Guidance
- **Risk Assessment & Migration Notes**: Low risk. Adds a new `date` attribute type to the metamodel DSL and validator, plus a direct bounded dependency `python-dateutil>=2.9.0,<3` (already present transitively in `uv.lock`). No breaking changes to existing metamodels or attribute types. Packaged MSI builds via `cx_Freeze` now include the `dateutil` package.
- **Behavioral Changes to Verify**:
  - Metamodels can declare `date` attributes (`mandatory`, `optional`, `multiple`, and conditional `if <bool_anchor>`).
  - String values starting with `YYYY-MM-DD` and accepted by `dateutil.parser.isoparse`, as well as native `datetime.date` / `datetime.datetime` objects, pass validation; other strings (`2026`, `20261128`, `2026-11`, `2026-W48`, `2026-332`, `28/11/2026`, whitespace-padded dates) and non-date primitives (`int`, `float`, `bool`, `None`) emit a `CAT_ATTRIBUTE` validation error in English and Russian.
- **Testing Hints for QA**:
  1. Run `analyze` with `--lang en` and `--lang ru` on a project whose metamodel uses `attribute due is optional date` and verify valid ISO-8601 dates pass while invalid dates report the localized error.
  2. Verify packaged MSI/frozen executable builds (`cx_Freeze`) import `dateutil.parser` without `ModuleNotFoundError`.

## Technical Summary
The commit cleanly implements the `date` metamodel attribute type across the Lark grammar, transformer, `ArtifactValidator._check_type`, en/ru `.po`/`.mo` localization catalogs, `pyproject.toml`/`uv.lock` packaging, reference documentation, and `tests/test_date_type.py`. All 36 new tests pass and `ruff` reports zero issues on the changed files.

## Findings

### CRITICAL
None

### HIGH
None

### MEDIUM
1. **`isoparse` accepts non-`T`/space separators and misparses `YYYY-MM-DD+HH:MM`** — `src/syntagmax/analyse.py` (lines 26, 278–283)
   - `_DATE_PREFIX = re.compile(r'^\d{4}-\d{2}-\d{2}')` only checks the first 10 characters before delegating to `dateutil.parser.isoparse(val)`.
   - `isoparse` accepts any single non-digit character between the date and time components:
     - `'2026-11-28_12:30'` is accepted as `datetime(2026, 11, 28, 12, 30)`, even though `docs/specs/metamodel-date-type.md` (Requirement 2) and `docs/reference/metamodel.md` (line 39) state that `T` or a space separates date and time.
     - `'2026-11-28+03:00'` is accepted as `datetime(2026, 11, 28, 3, 0)` (`+` treated as date/time separator and `03:00` as time, not a timezone offset).
   - **Recommendation**: If strict `T`/`t`/space separation is intended, check `len(val) == 10 or val[10] in ('T', 't', ' ')` (or enforce the separator in `_DATE_PREFIX`) before calling `isoparse`.

### LOW
1. **Unicode digits matched by `\d` in `_DATE_PREFIX`** — `src/syntagmax/analyse.py` (line 26)
   - `_DATE_PREFIX = re.compile(r'^\d{4}-\d{2}-\d{2}')` without `re.ASCII` matches non-ASCII Unicode digits (e.g. `'٢٠٢٦-١١-٢٨'`). `isoparse` still rejects them with `ValueError: ISO-8601 strings should contain only ASCII characters`, so correctness is preserved, but using `re.ASCII` (or `[0-9]`) fails fast on the regex without calling `isoparse`.
2. **Whole-file CRLF-to-LF line-ending churn** — `assets/notepadplusplus/syntagmax.xml` (lines 1–38), `src/syntagmax/resources/locales/en/LC_MESSAGES/messages.po`, `src/syntagmax/resources/locales/ru/LC_MESSAGES/messages.po`
   - `assets/notepadplusplus/syntagmax.xml` was converted from CRLF to LF across all 38 lines when only line 17 (`Words3`) changed; both `.po` files also have minor CRLF-to-LF diffs on unrelated blank lines. Preserving existing line endings avoids noisy diffs on Windows-oriented assets.
3. **Minor test matrix edge cases** — `tests/test_date_type.py` (lines 42–60)
   - `INVALID` covers `True`, `5`, `1.5`, and `None`, but does not include `False`, `0`, trailing newline (`'2026-11-28\n'`), or odd separators (`'2026-11-28_12:30'`).

## Validation Results

| Check | Result | Notes |
|---|---|---|
| Type check | Skipped | No standalone type checker configured |
| Lint (`uv run ruff check`) | Pass (baseline) | 0 errors in changed files; 11 pre-existing errors in unrelated test files |
| Tests (`uv run pytest tests -q`) | Pass (baseline) | 1236 passed (36/36 in `tests/test_date_type.py`); 12 pre-existing failures in `tests/test_change_baseline.py` |
| Lock check (`uv lock --check`) | Pass | Resolved 106 packages |
| i18n catalog check | Pass | Verified compiled `en` and `ru` `.mo` files return expected date error strings |

## Files Reviewed
- `assets/notepadplusplus/syntagmax.xml` — Modified
- `docs/reference/internal.md` — Modified
- `docs/reference/metamodel.md` — Modified
- `docs/specs/metamodel-date-type.md` — Modified
- `docs/tasks/metamodel-date-type/task-01-grammar-transformer.md` — Modified
- `docs/tasks/metamodel-date-type/task-02-date-validation.md` — Modified
- `docs/tasks/metamodel-date-type/task-03-dependency-packaging.md` — Modified
- `docs/tasks/metamodel-date-type/task-04-docs-and-listings.md` — Modified
- `docs/tasks/metamodel-date-type/task-05-date-tests.md` — Modified
- `pyproject.toml` — Modified
- `src/syntagmax/analyse.py` — Modified
- `src/syntagmax/metamodel.lark` — Modified
- `src/syntagmax/metamodel.py` — Modified
- `src/syntagmax/resources/locales/en/LC_MESSAGES/messages.mo` — Modified
- `src/syntagmax/resources/locales/en/LC_MESSAGES/messages.po` — Modified
- `src/syntagmax/resources/locales/ru/LC_MESSAGES/messages.mo` — Modified
- `src/syntagmax/resources/locales/ru/LC_MESSAGES/messages.po` — Modified
- `tests/test_date_type.py` — Added
- `uv.lock` — Modified

---

## Resolution (Autoflow `--auto`)

No CRITICAL or HIGH findings. Applied minimally:

- MEDIUM (arbitrary date-time separator): `_DATE_PREFIX` in `src/syntagmax/analyse.py` is now `\d{4}-\d{2}-\d{2}(?:[T ]|\Z)` (ASCII-only), so only end of string, `T`, or a space may follow the date; spec Req 2 updated accordingly.
- LOW (`re.ASCII`): applied together with the above.
- LOW (CRLF churn): confirmed (caused by text-mode rewrites). `assets/notepadplusplus/syntagmax.xml` and both `messages.po` files were restored from the previous revision with CRLF endings and the edits redone byte-safely; the `.mo` files were recompiled.
- LOW (test matrix): added `False`, `0`, `'2026-11-28\n'`, `'2026-11-28_12:30'`, `'2026-11-28+03:00'` to the invalid cases in `tests/test_date_type.py`.

Re-validation: `uv run pytest tests` gives 12 failed (baseline, `tests/test_change_baseline.py`) and 1241 passed; `uv run ruff check` reports the same 11 pre-existing errors and none in changed files.
