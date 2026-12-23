---
generated-by: "Plan Spec"
spec: docs/specs/pypi-quick-start-example.md
generated-at: 2026-12-23T08:30:00+02:00
status: resolved
round: 1
---

# Plan Questionnaire: Quick-Start Example for PyPI Installs

- **Seed(s)**: `docs/seed/pypi-quick-start-example.md`
- **Refining notes**: None (Autoflow, non-interactive; answers come from the seed, issue #192 comment and the user's later reply)

## Round 1 — 2026-12-23

### Q1: Delivery mechanism
- **Why it matters**: Decides CLI surface and packaging.
- **Recommended default**: `syntagmax init --example`.
- **Status**: `answered`
- **Answer**:
    <!-- USER_INPUT_START:Q1 -->
    Option 1: `syntagmax init --example` (issue #192 comment).
    <!-- USER_INPUT_END:Q1 -->

### Q2: Which example
- **Why it matters**: Scope of packaged data.
- **Recommended default**: `obsidian-driver` only.
- **Status**: `answered`
- **Answer**:
    <!-- USER_INPUT_START:Q2 -->
    `obsidian-driver` (issue #192 comment).
    <!-- USER_INPUT_END:Q2 -->

### Q3: Target directory
- **Why it matters**: Where files are written.
- **Recommended default**: Same directory `init` uses (current directory or `--cwd`).
- **Status**: `answered`
- **Answer**:
    <!-- USER_INPUT_START:Q3 -->
    The current init directory (issue #192 comment).
    <!-- USER_INPUT_END:Q3 -->

### Q4: Non-empty target directory
- **Why it matters**: Data-loss safety.
- **Recommended default**: Refuse.
- **Status**: `answered`
- **Answer**:
    <!-- USER_INPUT_START:Q4 -->
    refuse
    <!-- USER_INPUT_END:Q4 -->

### Q5: Pre-generated outputs
- **Why it matters**: The author asked for `.syntagmax/outputs/report.md` and `.syntagmax/tasks/*` to ship. `outputs/` is listed in `example/obsidian-driver/.syntagmax/.gitignore` and `report.md` is not tracked in git, so a source-of-truth packaging step cannot include it without committing a generated file that every demo run would dirty.
- **Recommended default**: Ship `.syntagmax/tasks/*` (tracked). Do not ship `outputs/`; `analyze` regenerates `report.md` in about 2 seconds. Revisit if the author wants `report.md` committed.
- **Status**: `default-applied` (partly answered: tasks shipped as requested; `report.md` deviation flagged)
- **Answer**:
    <!-- USER_INPUT_START:Q5 -->
    Ship pre-generated `.syntagmax/outputs/report.md` and `.syntagmax/tasks/*` (issue #192 comment).
    <!-- USER_INPUT_END:Q5 -->

### Q6: Single source of truth for example files
- **Why it matters**: Avoid a second copy of the example that drifts from `example/obsidian-driver`.
- **Recommended default**: Build-time inclusion of `example/obsidian-driver` into the wheel under `syntagmax/resources/`, no duplicated tree in `src/`.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q6 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q6 -->

### Q7: `change report` in the quick start
- **Why it matters**: `change report` requires `--base` and `--target` Git revisions, so the demo directory must be a Git repository with a commit.
- **Recommended default**: `init --example` does not run Git. The README quick start shows `git init`, `git add .`, `git commit`, then `change report --base HEAD --target working`.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q7 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q7 -->

### Q8: `init --example` and the empty-project scaffold
- **Why it matters**: `init` writes a generic `config.toml`, a minimal metamodel and `REQ/REQ-001.md`; the example has its own versions.
- **Recommended default**: With `--example`, only the example files are written (the generic scaffold is not). Example files fully define the project.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q8 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q8 -->

## Assumptions (applied if questions are left at their defaults)
- Q5: `outputs/` is not shipped; `tasks/*` is.
- Q6: wheel build includes `example/obsidian-driver` via build configuration; `__pycache__` and `outputs/` excluded.
- Q7: no Git operations performed by `init --example`.
- Q8: generic scaffold is skipped when `--example` is used.
- Linux/macOS verification is out of scope (author plans it separately).
