# Gating Feedback Report: GitHub Issue #192 "Make a quick-start example available to users who install from PyPI"

## 1. Metadata
- **Source File**: `https://github.com/flyvercity/syntagmax/issues/192` (author: vgrekhov, label: enhancement)
- **Date**: `2026-12-22`
- **Git Reference**: `main @ c4fe205`
- **Triage Status**: `ACCEPTED`

---

## 2. Critical Blockers
None. The issue is clear and its claims match the repository: `example/obsidian-driver` exists, `syntagmax init` exists (`src/syntagmax/init_cmd.py`), and the package already reads bundled files via `importlib.resources` (`syntagmax.resources`), so option 1 and 2 are technically plausible. The wheel-contents claim in `pyproject.toml` was taken from the issue and not re-verified.

---

## 3. What Was Extracted

### Requirements Summary
- **Functional**: One documented command or download gives a PyPI user a working example project; the README quick start uses it; `analyze --render-tree`, `trace --child REQ --parent SYS` and `change report` work on it.
- **Non-Functional**: No repository clone needed; clean-venv install; cross-platform; fast (about 2 s per command).

### Extracted Seed Specs
- [`docs/seed/pypi-quick-start-example.md`](../seed/pypi-quick-start-example.md): Delivery of the `obsidian-driver` demo to PyPI installs and a README quick start built on it.

---

## 4. Feedback & Clarifications Required

1. **Delivery option**: The issue lists three options "to be decided by the maintainers". The seed leaves this open for `Plan Spec`. Do you have a preference? Option 1 (`init --example`) gives the shortest user path and avoids guessing install locations. Option 3 avoids growing the wheel but adds a release step.
2. **Which example**: Only `obsidian-driver` is named. Should the others in `example/` (`simple-markdown-demo`, `plugin-demo`, `renumber-demo`, `error-handling`, `trace-tsv-plugin`) stay repo-only?
3. **Target folder behaviour** (if option 1): Should the command write into the current directory, a named subfolder, or refuse on a non-empty directory?
4. **Bundled outputs**: The example contains pre-generated `.syntagmax/outputs/report.md` and `.syntagmax/tasks/*`. Should the demo ship with them or start clean so the user generates them?
5. **Platform scope**: Observations come from Windows 11 only. Is Linux/macOS verification expected as part of "done"?

---

## 5. What Was Discarded

### Foreign Assumptions
- None.

### Implementation Details
- **Hatch wheel configuration detail** (`[tool.hatch.build.targets.wheel] packages = ["src/syntagmax"]`): kept only as background evidence of why examples are missing. How to change packaging is a planning decision.
- **Candidate mechanisms** (resources-based packaging, release-asset zip): retained as open options in the seed rather than requirements.
