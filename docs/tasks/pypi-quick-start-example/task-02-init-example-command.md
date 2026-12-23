---
generated-by: "Split Tasks"
source: docs/specs/pypi-quick-start-example.md
generated-at: 2026-12-23T09:30:00+02:00
inputs-ready: false
completed: false
status: not-started
---

# Task 02: `init --example` command

- [ ] **Completion**
- **Source spec**: `docs/specs/pypi-quick-start-example.md`
- **Depends on**: `task-01-packaging.md`
- **Blocks**: `task-03-tests.md`, `task-05-docs.md`
- **Parallelism**: `Run sequentially because it edits init_cmd.py, which task 01 also edits`

## Objective
Add the `--example` option to `syntagmax init` and the copy logic with refusal on non-empty directories.

## Scope & Traceability
- **Requirements / acceptance criteria**: 1, 3, 5, 6, 7
- **Testing & risk strategy items**: refusal, partial-copy failure, missing resource, permissions
- **Out of scope**: Git actions; generic scaffold when `--example` is set.

## Implementation Guidance
- **Files to create or modify**:
  - `src/syntagmax/init_cmd.py`: add `ExampleInitError(Exception)` and `init_example(cwd: str | None = None) -> None`. Resolve target like `init_project` (`Path(cwd) if cwd else Path.cwd()`). If the target exists and `any(target.iterdir())` (or exists and is a file), raise `ExampleInitError` whose message names the directory, says it must be empty, and suggests creating and entering a new empty directory or passing an existing empty directory via `--cwd` (the group-level `--cwd` requires an existing path). If the target is an existing regular file, raise a distinct "is not a directory" error. If `get_example_root()` is `None`, raise `ExampleInitError` with a message that the packaged example is missing and the installation looks incomplete. Create the target with `mkdir(parents=True, exist_ok=True)`. Copy by recursive `Traversable` traversal (`iterdir()`, `is_dir()`, `read_bytes()`) so it works for non-filesystem resources; write with `Path.write_bytes` (default permissions, so files are user-writable). Skip names `__pycache__`, `.pytest_cache`, `outputs` and `worktrees` (the last two only inside `.syntagmax`) and `*.pyc`. On any exception during the copy, remove only entries this call created (including the target directory itself if this call created it), then re-raise.
  - `src/syntagmax/cli.py`: on the `init` command add `@click.option('--example', is_flag=True, help='Write the obsidian-driver demo project (target directory must be empty)')`. When set, call `init_example(cwd)`, translating `ExampleInitError` to `click.ClickException`; print the location and the three next steps: `syntagmax --render-tree analyze`, `syntagmax trace --child REQ --parent SYS`, and `git init; git add .; git commit -m demo` followed by `syntagmax change report --base HEAD --target working`. When not set, existing behavior is unchanged.
- **Established patterns to follow**: existing `init` command body in `src/syntagmax/cli.py`; `u.pprint` for output.
- **Constraints and non-goals**: no overwrite path; `init_example` stays Click-free.

## Verification Requirements
- **Automated tests**: covered in task 03.
- **Manual / integration checks**: run the demo command in an empty temp directory and in a non-empty one.
- **Risk coverage**: data loss (refusal), partial population, missing resource, permission bits.
- **Demo command**: `$t = Join-Path $env:TEMP 'smx-ex'; Remove-Item -Recurse -Force $t -ErrorAction SilentlyContinue; New-Item -ItemType Directory $t | Out-Null; uv run syntagmax --cwd $t init --example; uv run syntagmax --cwd $t init --example; "exit $LASTEXITCODE"`
- **Expected result**: first call exits 0 and lists the project; second call exits non-zero with the "must be empty" message and `--cwd` hint.

## Handoff Notes
Task 03 tests the function and the CLI. The success message wording is free; tests should assert on the directory name and the word `empty`.