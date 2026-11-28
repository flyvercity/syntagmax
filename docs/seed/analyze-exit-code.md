---
generated-by: "Gate Input"
source: docs/drafts/pr-186-description.md
generated-at: 2026-11-28T12:34:47Z
draft: false
consumed: true
consumed-at: 2026-11-28T13:30:00Z
---

# Seed: Non-zero Exit Code from `analyze` on Errors

## Intent
The `analyze` command should return a non-zero exit code when it finds errors, so it can gate CI pipelines and scripts.

## Interface & Configuration
No new CLI options. Existing `analyze` behaviour changes only in its process exit code.

## Expected Behaviour & Examples
- No errors found: exit code 0.
- One or more errors found: non-zero exit code.
- Warnings alone do not change the exit code, unless the existing global `--warnings-as-errors` flag is given (then warnings count as errors).

## Constraints
- Output format is unchanged.

## Follow-up Tasks
- Update documentation / README
- Add functional examples
