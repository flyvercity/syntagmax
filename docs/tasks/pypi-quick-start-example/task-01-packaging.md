---
generated-by: "Split Tasks"
source: docs/specs/pypi-quick-start-example.md
generated-at: 2026-12-23T09:30:00+02:00
inputs-ready: false
completed: false
status: not-started
---

# Task 01: Package the example into the wheel and sdist

- [ ] **Completion**
- **Source spec**: `docs/specs/pypi-quick-start-example.md`
- **Depends on**: `None`
- **Blocks**: `task-02-init-example-command.md`, `task-04-msi-build.md`
- **Parallelism**: `Run sequentially because it edits pyproject.toml, which task 04 also edits`

## Objective
Make `example/obsidian-driver` available at `syntagmax/resources/example/obsidian-driver` in installed packages, with no duplicated tree in `src/`.

## Scope & Traceability
- **Requirements / acceptance criteria**: 2, 5
- **Testing & risk strategy items**: wheel/sdist contents; editable/dev installs; drift risk
- **Out of scope**: the command itself (task 02); MSI (task 04).

## Implementation Guidance
- **Files to create or modify**: `pyproject.toml`: add `[tool.hatch.build.targets.wheel.force-include]` mapping `"example/obsidian-driver" = "syntagmax/resources/example/obsidian-driver"`. Verify against the installed hatchling version (`uv run python -c "import hatchling; print(hatchling.__file__)"` and its docs) whether `exclude` patterns apply to force-included files.
- **Exclusions**: `__pycache__`, `*.pyc`, `.pytest_cache/`, `.syntagmax/outputs/`, `.syntagmax/worktrees/` must not reach the wheel. If hatch cannot exclude within a force-included directory, add a small build hook script under `scripts/` (next to `hatch_readme_hook.py`) that stages only the permitted files, and register it in `pyproject.toml`.
- **sdist**: confirm the sdist contains `example/obsidian-driver` (hatch sdist includes tracked files by default) so a wheel built from an sdist also contains the example. Add an explicit `[tool.hatch.build.targets.sdist]` include only if it does not.
- **Resolver**: add `get_example_root()` in `src/syntagmax/init_cmd.py` returning a `Traversable`: `importlib.resources.files('syntagmax.resources') / 'example' / 'obsidian-driver'` when it exists, else `<repo>/example/obsidian-driver` (dev checkout fallback, located relative to the package file), else `None`.
- **Established patterns to follow**: `src/syntagmax/ai.py` (`importlib.resources.files('syntagmax.resources')`).
- **Constraints and non-goals**: do not move or copy the example into `src/`. Do not change `example/` content.

## Verification Requirements
- **Automated tests**: `tests/test_example_packaging.py`: `get_example_root()` returns a non-`None` object containing `REQ/REQ-001.md` in the dev checkout; returns `None` when both locations are monkeypatched away.
- **Manual / integration checks**: build and list archive contents for both artifacts.
- **Risk coverage**: wheel/sdist contents, exclusions.
- **Demo command**: `uv build; uv run python scripts/check_example_archive.py` (a small helper script created by this task: it opens the newest wheel in `dist/` and prints offending entries, i.e. any name under `resources/example/obsidian-driver` containing `.pyc`, `__pycache__`, `.pytest_cache`, `/outputs/` or `/worktrees/`, then the count of `REQ/` entries; it also checks the newest sdist in `dist/` for `example/obsidian-driver/REQ/REQ-001.md`). The test in `tests/test_example_packaging.py` may import the same helper.
- **Expected result**: offending list empty, `REQ/` count greater than 0, sdist check passes.

## Handoff Notes
Task 02 depends on `get_example_root()` and its `Traversable` return type. The resolver must not assume a filesystem `Path`.