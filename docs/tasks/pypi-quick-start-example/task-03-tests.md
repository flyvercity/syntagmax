---
generated-by: "Split Tasks"
source: docs/specs/pypi-quick-start-example.md
generated-at: 2026-12-23T09:30:00+02:00
inputs-ready: false
completed: false
status: not-started
---

# Task 03: Tests for `init --example` and packaging

- [ ] **Completion**
- **Source spec**: `docs/specs/pypi-quick-start-example.md`
- **Depends on**: `task-02-init-example-command.md`
- **Blocks**: `None`
- **Parallelism**: `Safe with task-04-msi-build.md and task-05-docs.md (disjoint files)`

## Objective
Verify all acceptance criteria and critical risks, including a clean-environment wheel install outside the repository.

## Scope & Traceability
- **Requirements / acceptance criteria**: 1-7
- **Testing & risk strategy items**: CLI/unit, integration, packaging (wheel and sdist), clean-environment end to end, edge cases
- **Out of scope**: Linux/macOS runs.

## Implementation Guidance
- **Files to create or modify**: `tests/test_init_example.py` (new). Follow `tests/test_init_cmd.py` style (pytest, `tmp_path`, single quotes). Use `click.testing.CliRunner` with `syntagmax.cli.main` or the `rms` group as existing CLI tests do (check `tests/test_init.py` for the invocation pattern).
- **Cases**:
  1. empty `tmp_path`: expected files exist (`REQ/REQ-001.md`, `SYS/SYS-001.md`, `SYS/diagram.png`, `SYS/diagram.png.stmx`, `src/telemetry.py`, `.syntagmax/config.toml`, `.syntagmax/project.syntagmax`, `.syntagmax/publish.toml`, `.syntagmax/.gitignore`, at least one `.syntagmax/tasks/*.md`); no `outputs`, `worktrees`, `.pytest_cache`, `__pycache__` or `*.pyc` anywhere in the tree.
  2. non-empty directory (a file; a subdirectory; a lone `.git` directory): non-zero exit, message contains `empty`, directory content unchanged.
  3. target is an existing file: non-zero exit.
  4. function-level `init_example(str(path))` with a not-yet-existing directory: created and populated (the CLI `--cwd` option requires an existing path, so this is not a CLI case). Also assert `syntagmax init --help` output contains `--example` (criterion 7).
  5. missing resource (monkeypatch `get_example_root` to `None`): clear error, no traceback, nothing written.
  6. copy failure mid-way (monkeypatch the writer to raise after N files): created entries removed, directory empty again.
  7. written files are writable (`os.access(path, os.W_OK)`).
  8. `init` without `--example` still produces the existing scaffold (existing `tests/test_init_cmd.py` stays green).
  9. integration: after `init --example` into `tmp_path`, `--render-tree analyze` (group option before `analyze`) and `trace --child REQ --parent SYS` exit 0; then `git init`, `git add .`, commit (set `user.name`/`user.email` via `-c`), `change report --base HEAD --target working` exits 0.
  10. packaging (marked, skipped if `uv`/build backend unavailable): `uv build --out-dir <tmp>`; assert wheel and sdist contain the example files and no `.pyc`, `outputs/` or `worktrees/`.
  11. clean-environment end to end (same marker): create a venv in a temp directory outside the repo, install the built wheel, run `syntagmax init --example` (in an empty directory), `syntagmax --render-tree analyze` and `syntagmax trace --child REQ --parent SYS` there, assert exit 0.
- **Established patterns to follow**: `tests/test_init_cmd.py`, existing Git-based tests (search `tests/` for `git init` usage and reuse helpers).
- **Constraints and non-goals**: case 11 (installed wheel, cwd outside the repository) is the test of the packaged-resource path with no repository fallback available.

## Verification Requirements
- **Automated tests**: the file above.
- **Manual / integration checks**: none beyond the above.
- **Risk coverage**: refusal, partial state, missing resource, permissions, drift, fallback masking.
- **Demo command**: `uv run pytest tests/test_init_example.py tests/test_init_cmd.py tests/test_init.py -q`
- **Expected result**: all pass.

## Handoff Notes
Cases 10 and 11 are slow; mark them (for example `@pytest.mark.slow` if a marker exists, otherwise a module-level skip condition) rather than adding a new marker without registering it in `pyproject.toml`.