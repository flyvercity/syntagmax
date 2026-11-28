---
generated-by: "Split Tasks"
source: docs/specs/metamodel-date-type.md
generated-at: 2026-11-28T14:00:00Z
inputs-ready: false
completed: false
status: not-started
---

# Task 03: Declare `python-dateutil` and include it in packaged builds

- [ ] **Completion**
- **Source spec**: `docs/specs/metamodel-date-type.md`
- **Depends on**: `None`
- **Blocks**: `task-05-date-tests.md`
- **Parallelism**: Safe with `task-01-grammar-transformer.md`, `task-04-docs-and-listings.md`; touches `pyproject.toml`/`uv.lock` only

## Objective
Make `python-dateutil` a direct, bounded dependency and ensure the cx_Freeze MSI build bundles it.

## Scope & Traceability
- **Requirements / acceptance criteria**: Req 7
- **Testing & risk strategy items**: Packaging: dependency installs cleanly, `uv.lock` updated, `dateutil` in cx_Freeze packages.
- **Out of scope**: Building the MSI locally.

## Implementation Guidance
- **Files to create or modify**:
  - `pyproject.toml`: add `"python-dateutil>=2.9.0,<3"` to `[project].dependencies` (alphabetical-ish, after `python-benedict`); add `"dateutil"` to `[tool.cxfreeze.build_exe].packages`.
  - `uv.lock`: refresh with `uv lock` (python-dateutil is already locked transitively; the diff should only add the direct requirement under the `syntagmax` package).
- **Data/API/UI behaviour**: None at runtime.
- **Established patterns to follow**: `[tool.cxfreeze.build_exe].packages` list; `.github/workflows/build-msi.yml` uses `uv sync --frozen --group dev`, so `uv.lock` must be in sync.
- **Constraints and non-goals**: Use a bounded range per spec; verify the locked version satisfies it (`uv lock` will error otherwise). Do not upgrade other packages (`uv lock` without `--upgrade`).

## Verification Requirements
- **Automated tests**: Check: `uv lock --check` exits 0; `uv sync --frozen` succeeds; `git diff uv.lock` is small.
- **Manual / integration checks**: Read `.github/workflows/build-msi.yml` to confirm no separate dependency list exists there.
- **Risk coverage**: Packaging risk.
- **Demo command**: `uv lock --check && uv run python -c "import dateutil.parser; print(dateutil.__version__)"`
- **Expected result**: Exit 0 and a version >=2.9 printed.

## Handoff Notes
Task 01 and 03 can be merged in either order.
