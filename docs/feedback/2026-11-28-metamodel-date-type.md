# Deferred Items — metamodel-date-type

**Date**: 2026-11-28
**Source spec**: docs/specs/metamodel-date-type.md
**Mode**: autoflow

## Summary
The metamodel now supports a validation-only `date` attribute type (ISO-8601, `YYYY-MM-DD` prefix, `T`/space time separator), with en/ru messages, a declared `python-dateutil` dependency and updated type listings. Lenient parsing, date comparisons and a few polish items were intentionally left out.

## Deferred Items

| ID | Origin | Priority | Item | Rationale / Next Step |
|----|--------|----------|------|-----------------------|
| D1 | Critique 🤔 P3 | Medium | Decide whether `id is date` should be rejected by `validate_metamodel`; today it is syntactically accepted like the other types in the shared `?type` rule | Needs a product decision; low harm. Add a metamodel validation error if rejected. |
| D2 | Spec decision (Q2) | Medium | Lenient parsing "as `dateutil.parse` supports" (e.g. `28/11/2026`, `Nov 28`) was narrowed to strict ISO-8601 | Deliberate; revisit if users report valid-looking dates being rejected. Possible option: opt-in lenient mode. |
| D3 | Spec Req 5 | Low | Date comparison operators and date-based conditions | Out of scope (validation only); candidate for a future brainstorm/seed. |
| D4 | Task-level critique 💡 P1 | Low | Keep the identical `artifact REQ:` example blocks in `docs/reference/metamodel.md` and `README.md` in sync, and optionally add a `date` attribute to both | Not done; `date` is documented in the type list only. |
| D5 | Implementation note | Low | `uv.lock` was edited by hand (two lines) because the local `uv` rewrote unrelated lock metadata (revision 2 to 5, marker simplification) | Regenerate the lock with the project's standard `uv` version when convenient and confirm only the two `python-dateutil` lines differ. |
| D6 | Implementation note | Low | `scripts/update-translations.py` extracts and updates `.po` files but does not compile `.mo`; the message was added by hand and compiled with `pybabel compile` | Add a compile step to the script (or document it) so `.mo` files cannot be forgotten. |
| D7 | Spec Testing & Risk | Low | The MSI build was not run locally; packaging is verified only by reading `pyproject.toml` (`dateutil` in cx_Freeze packages) and by a unit test on the config | Confirm on the next MSI CI run that `dateutil` is bundled and `analyze` works with a `date` attribute. |
| D8 | Pre-existing | Medium | 12 failing tests in `tests/test_change_baseline.py` and 11 ruff errors in unrelated files (git identity missing in this environment, lint debt) | Not related to this spec; fix separately. |

## Suggested Follow-up
D1 (quick decision) and D2 (watch for user reports) are the candidates for the next iteration; D6 is a small tooling fix.
