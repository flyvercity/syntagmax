---
generated-by: "Plan Spec"
source: docs/seed/pypi-quick-start-example.md
generated-at: 2026-12-23T08:30:00+02:00
status: implemented
critiqued-revision: 0e6c62a
---

# Spec: Quick-Start Example for PyPI Installs (`init --example`)

## Problem Statement

A user who installs Syntagmax with `pip install syntagmax` has no way to get a populated project. The wheel is built from `src/syntagmax` only, so `example/` is absent. `syntagmax init` writes an empty project (generic `config.toml`, minimal metamodel, `REQ/REQ-001.md`). The README quick start only shows `uv run ... --cwd ./example/obsidian-driver/`, which works in a repository clone. Source: GitHub issue #192.

## Requirements

Acceptance criteria (user-observable):

1. `syntagmax init --example` writes the `obsidian-driver` demo project into the target directory (current directory, or `--cwd`).
2. It works from a PyPI-installed wheel in a clean virtual environment, without the repository.
3. If the target directory contains any entry (file or directory), the command exits non-zero with a clear message, and writes nothing.
4. In the freshly written demo, `syntagmax --render-tree analyze` and `syntagmax trace --child REQ --parent SYS` exit 0 (`--render-tree` and `--cwd` are group-level options; `--cwd` must name an existing directory). After `git init`, `git add .` and a commit, `change report --base HEAD --target working` exits 0.
5. The demo contains the example's tracked files, including `.syntagmax/tasks/*`, `.syntagmax/config.toml`, `.syntagmax/project.syntagmax`, `.syntagmax/publish.toml`, `.syntagmax/.gitignore`, `REQ/`, `SYS/` (including `diagram.png` and `diagram.png.stmx`), `src/` and `tests/`. It contains no `__pycache__` or `.pyc` files, no `.pytest_cache/`, and no `.syntagmax/outputs/` or `.syntagmax/worktrees/`.
6. `syntagmax init` without `--example` behaves exactly as today.
7. `syntagmax init --help` documents `--example`.
8. The README quick start leads with `pip install syntagmax`, then `init --example`, then the three commands above (with the Git steps for `change report`). The development-environment demo remains as a secondary section.
9. `CHANGELOG.md` `[Unreleased]` records the feature.

Out of scope: other example directories; Linux/macOS verification (planned by the author); running Git from `init --example`; shipping `outputs/report.md` (see Resolved Decisions, Q5).

## Background

- `src/syntagmax/cli.py`: `init` is a Click command on the `rms` group; it reads `cwd` from `ctx.obj` and calls `init_project(cwd)`, then prints a success line.
- `src/syntagmax/init_cmd.py`: `init_project(cwd)` creates `.syntagmax/` (generated `config.toml`, `project.syntagmax`, `.gitignore`) and `REQ/REQ-001.md` if `REQ/` is empty. It does not check for existing content and overwrites the three `.syntagmax` files.
- Resource loading precedent: `ai.py` reads package data with `importlib.resources.files('syntagmax.resources')`. `syntagmax/resources/` is a package (has `__init__.py`).
- Build: hatchling, `[tool.hatch.build.targets.wheel] packages = ["src/syntagmax"]`. A cx_Freeze MSI build lists `syntagmax` under `packages`.
- `example/obsidian-driver` tracked files are listed by `git ls-files`. `.syntagmax/.gitignore` ignores `outputs/` and `worktrees/`, so `outputs/report.md` is untracked. A local `tests/__pycache__` exists but is untracked.
- Verified locally: on a copy of the example without `outputs/`, `analyze` and `trace` exit 0 with no Git repository. `change report` requires `--base` and `--target` and operates on a Git repository.
- Existing tests: `tests/test_init.py`, `tests/test_init_cmd.py`. Ruff line length 160, single quotes. Project convention: dev commands via `uv run`.

## Proposed Solution

```mermaid
flowchart LR
    A[example/obsidian-driver<br/>tracked files] -->|wheel build inclusion| B[syntagmax/resources/example/obsidian-driver<br/>in installed package]
    C[syntagmax init --example] --> D{target dir empty?}
    D -- no --> E[error, exit non-zero, nothing written]
    D -- yes --> F[copy resource tree to target]
    B --> F
```

1. **Packaging (single source of truth).** The wheel build includes `example/obsidian-driver` under `syntagmax/resources/example/obsidian-driver` using hatch build configuration, so no second copy lives in `src/`. The build excludes `__pycache__`, `*.pyc`, `.pytest_cache/`, `.syntagmax/outputs/` and `.syntagmax/worktrees/`, and applies to both the wheel and the sdist (so a wheel built from an sdist also contains the example). Where the hatch mechanism does not apply to editable installs, the loader falls back to `<repo>/example/obsidian-driver` when the packaged path is missing, so `uv run` in a clone keeps working. The implementation verifies the exact hatch option against the installed hatchling version.
2. **CLI.** `init` gains `--example` (flag). Without it, behavior is unchanged.
3. **Behavior of `init_example(cwd)`** (new function in `init_cmd.py`):
   - Resolve target as `init_project` does.
   - If the target exists and has any entry, raise a `click.ClickException`-style error naming the directory and saying the directory must be empty and suggesting to create and enter a new empty directory (or pass an existing empty one via `--cwd`). Nothing is written. If the target does not exist, create it.
   - Read the packaged resources through `importlib.resources` `Traversable` traversal (`iterdir()`, `read_bytes()`) or `as_file()`, never assuming `files()` returns a filesystem `Path` (zipped and frozen builds). Copy the packaged tree recursively, skipping `__pycache__`, `*.pyc`, `.pytest_cache/`, `outputs/` and `worktrees/` (defensive, in case the source tree is dirty in a development fallback).
   - Do not write the generic scaffold.
   - Print the created location and the three next commands.
4. **MSI.** The cx_Freeze configuration must include the packaged example resources (`include_files`), or the risk is explicitly accepted and recorded.
5. **Docs.** README quick-start rewrite; CHANGELOG entry.

Data model: none. The resource tree is plain files.

## Testing & Risk Strategy

Critical paths: wheel contents; `init --example` into an empty directory; refusal on non-empty directory; commands run on the written demo.

Test levels:
- Unit/CLI (pytest, `click.testing.CliRunner`, `tmp_path`): `init --example` writes expected files (`REQ/REQ-001.md`, `SYS/SYS-001.md`, `.syntagmax/config.toml`, `.syntagmax/tasks/*`, `SYS/diagram.png`), writes no `outputs/` and no `__pycache__`; refuses on a directory with any file or subdirectory and leaves it unchanged; works with `--cwd` to a not-yet-existing directory; `init` without `--example` is unchanged (existing tests still pass).
- Integration: after `init --example`, run `analyze` and `trace --child REQ --parent SYS` through the CLI and assert exit 0; with `git init` + commit in the temp dir, run `change report --base HEAD --target working` and assert exit 0.
- Packaging: build the wheel and the sdist (`uv build`) and assert both archives contain the example files and no `.pyc`, `outputs/` or `worktrees/`.
- Clean-environment end-to-end (required; the dev-checkout fallback can mask a broken wheel): install the built wheel into a fresh virtual environment, run from a temporary directory outside the repository, and run `syntagmax init --example`, `syntagmax --render-tree analyze` and `syntagmax trace --child REQ --parent SYS`, asserting exit 0. In-repo tests of the packaged-resource path run with the repository fallback disabled.

Edge/failure cases: target is an existing file; target contains only a hidden file such as `.git`; read-only target; resource missing (clear error message, not a traceback); Windows path separators.

Risks and mitigations:
- *Example drift between `example/` and tests*: single source via build inclusion; tests exercise the real example.
- *Editable/dev installs miss the included files*: repository fallback plus a test for the fallback path.
- *Frozen (MSI) build lacks the files*: configure `include_files` or record the gap in Finalize.
- *Stale demo content (version-dependent config)*: the integration test fails when the example stops working.
- *Data loss*: refusal on any non-empty directory; no overwrite path exists.
- Security: copy uses only packaged paths, so no user-controlled path traversal beyond the target directory the user already chose.

## Task Outline

1. **Packaging**: include the example in the wheel under `syntagmax/resources/`, with exclusions; add dev-checkout fallback resolution. Outcome: example files available to code in both installed and checkout modes. Depends on: none.
2. **Command**: add `init_example` and the `--example` flag with the refusal rule. Outcome: criteria 1, 3, 6, 7. Depends on: 1.
3. **Tests**: CLI, integration and wheel-content tests. Outcome: criteria 1-6 verified. Depends on: 2.
4. **MSI build**: include the resources in the cx_Freeze configuration or document the gap. Depends on: 1.
5. **Docs**: README quick start and CHANGELOG. Outcome: criteria 8, 9. Depends on: 2.

## Resolved Decisions

| Id | Decision | Source |
|----|----------|--------|
| Q1 | `syntagmax init --example` | answered (issue #192 comment) |
| Q2 | `obsidian-driver` only | answered |
| Q3 | Write into the current init directory (`--cwd` honored) | answered |
| Q4 | Refuse on non-empty directory | answered (user reply "refuse") |
| Q5 | Ship `.syntagmax/tasks/*`; do not ship `outputs/report.md` (gitignored and untracked; `analyze` regenerates it). **Deviates from the author's request; revisit if `report.md` must ship (it would have to be force-added to git).** | default-applied |
| Q6 | Build-time inclusion of `example/obsidian-driver`, no duplicate tree | default-applied |
| Q7 | No Git actions in `init --example`; README documents `git init`/commit before `change report` | default-applied |
| Q8 | `--example` skips the generic scaffold | default-applied |
