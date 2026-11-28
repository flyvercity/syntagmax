---
generated-by: "Gate Input"
source: docs/drafts/pr-186-description.md
generated-at: 2026-11-28T12:34:47Z
draft: false
consumed: true
consumed-at: 2026-11-28T13:30:00Z
---

# Seed: Global `--json` Output Flag

## Intent
Allow tool output to be consumed by other programs. A global `--json` flag makes the tool emit machine-readable JSON reports instead of Markdown reports.

## Interface & Configuration
- New global CLI flag: `--json`.
- Applies to every command that generates Markdown reports (including change and tracing).

## Expected Behaviour & Examples
- Without `--json`: behaviour unchanged (Markdown).
- With `--json`: every Markdown-generating command emits equivalent JSON instead.
- The JSON schemas are chosen during planning and must be documented.

## Constraints
- JSON structure should be stable and documented.

## Follow-up Tasks
- Update documentation / README
- Add functional examples
