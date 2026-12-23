# Deferred Items - pypi-quick-start-example

**Date**: 2026-12-23
**Source spec**: docs/specs/pypi-quick-start-example.md
**Mode**: autoflow

## Summary
`syntagmax init --example` now writes the `obsidian-driver` demo from the installed package into an empty directory, and the README quick start uses it. Pre-generated `outputs/report.md` was not shipped, and several non-blocking critique and review items were left for later.

## Deferred Items

| ID | Origin | Priority | Item | Rationale / Next Step |
|----|--------|----------|------|-----------------------|
| D1 | Critique [Q] P1 | High | Author asked to ship `.syntagmax/outputs/report.md`; it is gitignored and untracked, so it is not shipped (`analyze` regenerates it) | Confirm with the issue author (vgrekhov) on issue #192; shipping it would need a force-added file |
| D2 | Critique [Q] E7 / Code Review MEDIUM | Medium | MSI (cx_Freeze) `include_files` was added but not built or verified, and it copies the directory unfiltered | Build the MSI via `.github/workflows/build-msi.yml`, check `lib/syntagmax/resources/example`, and filter `outputs/` and `worktrees/` |
| D3 | Critique [REC] E4 / Code Review MEDIUM | Medium | Raw `OSError`/`PermissionError`/broken-symlink target in `init_example` surfaces as a traceback instead of `ExampleInitError` | Wrap filesystem errors in `ExampleInitError` in `src/syntagmax/init_cmd.py` |
| D4 | Critique [REC] P3 | Low | Copied files are written with default permissions; read-only `site-packages` mode bits are not preserved (verified writable in tests) | None unless a platform shows otherwise |
| D5 | Code Review LOW | Low | Exclusion rules differ slightly between `scripts/hatch_example_hook.py` (any depth) and `src/syntagmax/init_cmd.py` (only under `.syntagmax`); `_copy_tree` buffers whole files; `scripts/check_example_archive.py` does not close the zip handle or explain a missing archive | Align the rules and tidy the helpers |
| D6 | Seed constraint | Medium | Linux and macOS were not verified; the author plans these tests | Run `uv run python -m pytest tests/test_init_example.py -m slow` on both |
| D7 | Implementation | Low | Repository-wide `ruff format --check` reports 58 pre-existing files; only the new files were formatted | Separate formatting cleanup if wanted |

## Suggested Follow-up
D1 (author decision) and D2 (MSI build check) before the next release; D3 as a small fix.