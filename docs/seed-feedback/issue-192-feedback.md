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

Answered by vgrekhov in the issue comment of 2026-12-22 (applied to the seed):

1. **Delivery option** (resolved): Option 1, `syntagmax init --example`.
2. **Which example** (resolved): `obsidian-driver` only; the others stay repo-only.
3. **Target folder behaviour** (partly resolved): write into the current init directory. **Still open:** what should happen if that directory already contains files (refuse, merge, overwrite)? Left for `Plan Spec` unless you decide now.
4. **Bundled outputs** (resolved): ship with pre-generated `.syntagmax/outputs/report.md` and `.syntagmax/tasks/*`.
5. **Platform scope** (resolved): Windows 11 verified; Linux/macOS tests planned, not a precondition.

---

## 5. What Was Discarded

### Foreign Assumptions
- None.

### Implementation Details
- **Hatch wheel configuration detail** (`[tool.hatch.build.targets.wheel] packages = ["src/syntagmax"]`): kept only as background evidence of why examples are missing. How to change packaging is a planning decision.
- **Candidate mechanisms** (resources-based packaging, release-asset zip): retained as open options in the seed rather than requirements.
