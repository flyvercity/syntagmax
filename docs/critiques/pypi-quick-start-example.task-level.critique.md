---
generated-by: "Handoff Critique"
generated-at: 2026-12-23T10:00:00+02:00
status: applied
target: docs/specs/pypi-quick-start-example.md
target-revision: b5a1662
---

# Task-Level Adversarial Review: Quick-Start Example for PyPI Installs (`init --example`)

## Executive Summary

The task breakdown (`task-01` through `task-05` plus `summary.md`) is well-structured, cleanly separates packaging, CLI/command logic, testing, MSI, and docs, and identifies the main shared-file hazards (`pyproject.toml` and `src/syntagmax/init_cmd.py`). However, three blocking issues (`[MUST]`) must be resolved before implementation:

1. **Contradictory `--render-tree` flag placement** between the Spec/Task 03 (`analyze --render-tree`) and Task 02/Task 05 (`syntagmax --render-tree analyze`).
2. **Broken PowerShell quoting** in the verification demo commands of `task-01-packaging.md` and `task-04-msi-build.md` (nested unescaped single quotes).
3. **Missing third next-step command** in `task-02-init-example-command.md` compared to the Spec's Proposed Solution #3.

Several non-blocking `[REC]` gaps exist in test assertions (missing automated checks for `SYS/diagram.png.stmx`, `.pytest_cache`, `init --help`, and `--render-tree` in integration Case 9) and demo commands.

---

## Product Lens

- **User-facing CLI output mismatch (`task-02-init-example-command.md`)**: Spec Proposed Solution #3 requires `init --example` to print "the created location and the three next commands". Task 02 only specifies printing `analyze` and `trace`, omitting the third command (`change report --base HEAD --target working` after `git init` and commit). Users following only the CLI output will miss the `change report` step.
- **Command syntax contradiction (`task-02-init-example-command.md`, `task-05-docs.md`)**: Spec Acceptance Criterion 4 and Task 03 Case 11 use `analyze --render-tree`, whereas Task 02 and Task 05 use `syntagmax --render-tree analyze`. If `--render-tree` is a subcommand option on `analyze` rather than a group option on `rms`, the printed hint and README quick start will fail for users.
- **Error message clarity when target is a file (`task-02-init-example-command.md`)**: Raising a "must be empty" error when the target path is an existing regular file is confusing; stating that the path exists and is not a directory is clearer.

---

## Engineering Lens

### Architecture & Dependencies
- **Single source of truth & `Traversable` design (`task-01-packaging.md`, `task-02-init-example-command.md`)**: Using `hatch` `force-include` (or a staging build hook under `scripts/` alongside `scripts/hatch_readme_hook.py`) with `importlib.resources.files('syntagmax.resources')` and a dev-checkout fallback in `get_example_root()` is sound and avoids duplicating `example/obsidian-driver` in `src/`.
- **MSI / cx_Freeze resource resolution (`task-04-msi-build.md`)**: Mapping `example/obsidian-driver` to `lib/syntagmax/resources/example/obsidian-driver` assumes `syntagmax.resources` is not bundled into `library.zip` by cx_Freeze. If `syntagmax.resources` is zipped, `importlib.resources.files('syntagmax.resources')` will inspect the zip archive rather than `lib/syntagmax/resources/`. Task 04 rightly flags checking `.github/workflows/build-msi.yml`.

### Failure Modes & Security
- **Mid-copy rollback (`task-02-init-example-command.md`)**: Removing only entries created by the current call prevents data loss if `target` is `.` (though `target` must already be empty). However, if `init_example` created `target` itself (e.g., via `--cwd <new-dir>`), it is unspecified whether `target` itself is also removed on failure.
- **Path traversal / permissions**: Copying strictly from packaged `Traversable` entries into a user-chosen empty directory avoids traversal risks, and using `Path.write_bytes` ensures writable files on Windows (unlike copying read-only wheel/zip metadata).

### Testing Strategy & Operational Readiness
- **Missing automated assertions (`task-03-tests.md`)**:
  - Case 1 omits `SYS/diagram.png.stmx` and `.pytest_cache` from its assertions, even though Acceptance Criterion 5 explicitly names both.
  - Case 9 runs `analyze` without `--render-tree`, whereas Acceptance Criterion 4 specifies `analyze --render-tree`.
  - Acceptance Criterion 7 (`syntagmax init --help` documents `--example`) has no automated test case in `task-03-tests.md`.
- **Fallback-disabling constraint (`task-03-tests.md`)**: Task 03 states that the repository fallback must be disabled in Case 11 "and in a case that asserts the packaged-resource path resolves", yet no case in Cases 1-11 tests the packaged-resource path in-repo (where `src/syntagmax/resources/example` does not exist in an editable install). Case 11 (installed wheel in a temp venv outside the repo) is the actual test of the packaged-resource path.

---

## Cross-Lens Assessment

### Task Traceability
| Spec Criterion / Risk | Mapped Task(s) | Verification Status |
|---|---|---|
| AC 1 (`init --example` writes demo, `--cwd`) | Task 02, Task 03 | Covered (Cases 1, 4) |
| AC 2 (works from PyPI wheel in clean venv) | Task 01, Task 03 | Covered (Cases 10, 11) |
| AC 3 (refuse non-empty dir, write nothing) | Task 02, Task 03 | Covered (Cases 2, 3) |
| AC 4 (`analyze --render-tree`, `trace`, `change report` exit 0) | Task 03, Task 05 | Partial: Case 9 omits `--render-tree`; Task 05 demo omits `analyze` & `trace` |
| AC 5 (tracked files present; no `__pycache__`, `.pyc`, `.pytest_cache`, `outputs`, `worktrees`) | Task 01, Task 03 | Partial: Case 1 omits `diagram.png.stmx` and `.pytest_cache`; Task 01 demo omits `__pycache__` and `.pytest_cache` |
| AC 6 (`init` without `--example` unchanged) | Task 02, Task 03 | Covered (Case 8 / existing tests) |
| AC 7 (`init --help` documents `--example`) | Task 02 | Gap: no automated test in Task 03 |
| AC 8 (README quick start) | Task 05 | Partial: `--render-tree` placement conflicts with Spec |
| AC 9 (CHANGELOG `[Unreleased]`) | Task 05 | Covered by manual check |
| MSI / frozen build risk | Task 04 | Open question on cx_Freeze layout |

### Implementation Readiness
- Grounded in codebase facts: `init_project()` in `src/syntagmax/init_cmd.py`, `ctx.obj` `cwd` in `src/syntagmax/cli.py`, `hatchling` with `packages=['src/syntagmax']`, `scripts/hatch_readme_hook.py`, `syntagmax/resources` package.
- Minor inconsistency: `task-01-packaging.md` introduces `tests/test_example_packaging.py`, which is not mentioned in `summary.md` Coverage Map or Integration Checkpoint.

### Verification Readiness
- **Broken demo commands**: Both `task-01-packaging.md` and `task-04-msi-build.md` use unescaped single quotes inside `'...'` in `uv run python -c '...'`, which will fail with a syntax error in Windows PowerShell 5.1.
- **Incomplete README demo command**: `task-05-docs.md` demo command skips `analyze` and `trace` and jumps from `init --example` to `git init` and `change report`.

### Orchestration Risks
- `summary.md` correctly sequences `01 -> 02 -> (03, 05)` and `01 -> 04`, and explicitly forbids running `01` & `04` (`pyproject.toml`) or `01` & `02` (`src/syntagmax/init_cmd.py`) concurrently. Parallelizing `03`, `04`, and `05` after `02` is safe (disjoint files).

---

## Findings Table

| ID | Lens | Severity | Category | Affected Spec Section / Task File | Finding | Suggestion |
|---|---|---|---|---|---|---|
| F1 | Product / Engineering | [MUST] | CLI Consistency | `task-02-init-example-command.md`, `task-05-docs.md` (vs Spec AC 4 & `task-03-tests.md`) | `--render-tree` placement contradicts the Spec: Spec AC 4 and Task 03 Case 11 use `analyze --render-tree`, while Task 02 and Task 05 use `syntagmax --render-tree analyze`. | Check `src/syntagmax/cli.py` for whether `--render-tree` belongs to `rms` or `analyze`, and align Task 02, Task 05, Spec AC 4, and Task 03. |
| F2 | Engineering | [MUST] | Verification Readiness | `task-01-packaging.md`, `task-04-msi-build.md` (Demo command) | Both demo commands nest unescaped single quotes inside `uv run python -c '...'`, causing a syntax error in PowerShell. | Use double quotes for the inner Python strings (e.g. `uv run python -c "..."` with escaped inner quotes or single quotes inside double quotes). |
| F3 | Product | [MUST] | Spec Alignment | `task-02-init-example-command.md` (vs Spec Proposed Solution #3) | Task 02 prints only `analyze` and `trace` as next steps, omitting the third command (`change report --base HEAD --target working` with `git init`/commit) required by Spec Proposed Solution #3. | Include the Git init/commit + `syntagmax change report --base HEAD --target working` next step in the `init --example` CLI output. |
| F4 | Engineering | [REC] | Testing Strategy | `task-03-tests.md` (Cases 1, 9, AC 7) | Case 1 omits `SYS/diagram.png.stmx` and `.pytest_cache`; Case 9 runs `analyze` without `--render-tree`; no test case verifies `syntagmax init --help` contains `--example` (AC 7). | Add `diagram.png.stmx` and `.pytest_cache` assertions to Case 1, `--render-tree` to Case 9, and a `CliRunner` test for `init --help`. |
| F5 | Engineering | [REC] | Verification Readiness | `task-01-packaging.md` (Demo command) & `summary.md` | Task 01 demo command checks `.pyc`, `/outputs/`, `/worktrees/` in the wheel but omits `__pycache__`, `.pytest_cache`, and the `tar tzf` sdist check; `tests/test_example_packaging.py` is omitted from `summary.md`. | Expand Task 01 demo command to check `__pycache__`, `.pytest_cache`, and sdist contents, and reference `tests/test_example_packaging.py` in `summary.md`. |
| F6 | Engineering | [REC] | Failure Modes | `task-02-init-example-command.md` | When target is an existing file, "must be empty" is misleading; also, if `init_example` creates `target` (via `--cwd`) and fails mid-copy, it is unclear if the newly created empty `target` dir is removed. | Emit a distinct "is not a directory" error for existing files, and remove `target` on rollback only if `init_example` created it. |
| F7 | Engineering | [REC] | Verification Readiness | `task-05-docs.md` (Demo command) | Demo command jumps from `init --example` to `git init` and `change report`, skipping `analyze` and `trace` from the README sequence. | Include `analyze` and `trace --child REQ --parent SYS` in the Task 05 demo command. |
| F8 | Engineering | [REC] | Testing Strategy | `task-03-tests.md` (Constraints) | Constraint asks for a separate case disabling the repo fallback to assert the packaged-resource path resolves, which is redundant with Case 11 and cannot pass in an editable checkout without wheel installation. | Clarify that Case 11 (installed wheel outside the repo) satisfies this constraint. |
| F9 | Engineering | [Q] | Operational Readiness | `task-04-msi-build.md` | If cx_Freeze bundles `syntagmax.resources` into `library.zip`, `include_files` targeting `lib/syntagmax/resources/example/obsidian-driver` on disk may not be resolved by `importlib.resources.files('syntagmax.resources')`. | Verify `zip_include_packages` and frozen layout in `.github/workflows/build-msi.yml` before finalizing the `include_files` target path. |

---

## Verdict

**CONDITIONAL PASS -- Address `[MUST]` items F1-F3 before starting Task 02/Task 05.** Task 01 can proceed once F2's demo command quoting is fixed; resolve F1 against `src/syntagmax/cli.py` and update Task 02/03/05 accordingly.

---

Autoflow --task-level --auto: only [MUST] findings F1-F3 were applied (task files and spec acceptance criterion 4). Additional grounding fix by the lead agent: the group-level --cwd option requires an existing path (click.Path(exists=True)), so test case 4 became function-level and the refusal hint was reworded. [REC] and [Q] items are preserved for human review.
