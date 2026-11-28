---
generated-by: "Gate Input"
source: docs/drafts/pr-186-description.md
generated-at: 2026-11-28T12:34:47Z
draft: true
consumed: false
consumed-at:
---

# Seed: Global `--json` Output Flag

## Intent
Allow tool output to be consumed by other programs. A global `--json` flag makes the tool emit machine-readable JSON reports instead of Markdown reports.

## Interface & Configuration
- New global CLI flag: `--json`.
- Initially applies to the reports of the change (`change`) and tracing commands.

## Expected Behaviour & Examples
- Without `--json`: behaviour unchanged (Markdown).
- With `--json`: change and tracing reports are written as JSON with equivalent content.
- Behaviour for commands without a JSON report is to be decided in planning.

## Constraints
- JSON structure should be stable and documented.

## Follow-up Tasks
- Update documentation / README
- Add functional examples
