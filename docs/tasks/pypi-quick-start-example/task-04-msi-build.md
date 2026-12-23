---
generated-by: "Split Tasks"
source: docs/specs/pypi-quick-start-example.md
generated-at: 2026-12-23T09:30:00+02:00
inputs-ready: false
completed: false
status: not-started
---

# Task 04: Include the example in the MSI (cx_Freeze) build

- [ ] **Completion**
- **Source spec**: `docs/specs/pypi-quick-start-example.md`
- **Depends on**: `task-01-packaging.md`
- **Blocks**: `None`
- **Parallelism**: `Safe with task-03 and task-05; edits pyproject.toml, so run after task 01 completes`

## Objective
Make `init --example` work in the frozen build or record the gap.

## Scope & Traceability
- **Requirements / acceptance criteria**: 2 (frozen distribution), Testing & Risk Strategy (MSI risk)
- **Out of scope**: building or signing the MSI in this task.

## Implementation Guidance
- **Files to create or modify**: `pyproject.toml` `[tool.cxfreeze.build_exe]`: add `include_files` entry mapping `example/obsidian-driver` to `lib/syntagmax/resources/example/obsidian-driver` (verify the frozen package layout in `.github/workflows/build-msi.yml` and cx_Freeze docs before choosing the target path). If this cannot be verified without building the MSI, add the entry anyway and list "MSI not built locally" as a Finalize item.
- **Established patterns to follow**: existing `[tool.cxfreeze.build_exe]` table.

## Verification Requirements
- **Automated tests**: none (build-only).
- **Manual / integration checks**: inspect `build-msi.yml` to confirm which command builds the MSI and that `example/` is present in that checkout.
- **Risk coverage**: frozen build lacking resources.
- **Demo command**: `uv run python -c "import tomllib; print(tomllib.load(open('pyproject.toml','rb'))['tool']['cxfreeze']['build_exe'].get('include_files'))"`
- **Expected result**: prints the configured mapping.

## Handoff Notes
If `get_example_root()` runs in a frozen build, the `Traversable` returned by `importlib.resources.files` must still resolve; task 02 avoids assuming `Path`.