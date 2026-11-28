# Task Summary: `date` Attribute Type in the Metamodel

- **Source spec**: `docs/specs/metamodel-date-type.md`
- **Task directory**: `docs/tasks/metamodel-date-type/`
- **Status**: `ready`

## Execution Order
1. `task-01-grammar-transformer.md` - the type must parse first.
2. `task-03-dependency-packaging.md` - independent; declare the dependency before relying on it.
3. `task-04-docs-and-listings.md` - independent; docs written against the spec'd behaviour.
4. `task-02-date-validation.md` - needs task 01 (and benefits from 03).
5. `task-05-date-tests.md` - full coverage and integration.

## Dependencies & Parallel Work
- **Sequential constraints**: 01 -> 02 -> 05; 03 -> 05.
- **Safe parallel groups**: {01, 03, 04}.
- **Shared-file / integration warnings**: `tests/test_date_type.py` is created by 01 and extended by 02 and 05 (sequential only). `messages.po`/`.mo` are touched only by 02.

## Coverage Map
| Spec requirement / acceptance criterion | Risk or testing-strategy item | Task(s) | Verification evidence |
|---|---|---|---|
| Req 1 DSL accepts `date` (multiple, conditions) | Parser tests | 01, 05 | `tests/test_date_type.py` |
| Req 2 string validity (`YYYY-MM-DD` prefix + isoparse) | Validation matrix | 02, 05 | `tests/test_date_type.py` |
| Req 3 native date/datetime valid; int/float/bool invalid | Validation matrix | 02, 05 | `tests/test_date_type.py` |
| Req 4 localized Attribute error (en, ru) | Localization | 02, 05 | ru test; compiled `.mo` |
| Req 5 validation only | - | 02 | no new operators in diff |
| Req 6 existing metamodels unchanged | Regression | 01, 05 | full suite vs. baseline |
| Req 7 dependency + packaging | Packaging | 03, 05 | `uv lock --check`; pyproject test |
| Req 8 type listings | Docs | 04 | grep check |

## Shared Test and Demo Setup
`uv run pytest tests -q` (baseline: 12 failures in `tests/test_change_baseline.py` due to git identity in this environment) and `uv run ruff check` (baseline: 11 errors in unrelated files).

## Integration Checkpoint
1. `uv lock --check`
2. `uv run pytest tests/test_date_type.py tests/test_i18n.py -q`
3. `uv run pytest tests -q` - only baseline failures.
4. `uv run ruff check` - no new errors (also `uv run ruff format --check` on touched files if the project uses it).

## Open Questions
- None blocking. (Critique P3, whether `id is date` should be rejected, is deferred to human review.)
