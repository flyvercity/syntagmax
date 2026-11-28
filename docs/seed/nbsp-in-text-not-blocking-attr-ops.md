---
generated-by: "Gate Input"
source: docs/drafts/pr-186-description.md
generated-at: 2026-11-28T12:34:47Z
draft: true
consumed: false
consumed-at:
---

# Seed: NBSP in Body Text Must Not Block Attribute Operations

## Intent
A non-breaking space (NBSP) that appears only in an artifact's free text (contents) should not prevent attribute operations (e.g. `edit attrs` add/del/replace) on that artifact. Attribute operations should be blocked only when the NBSP is in the attributes themselves.

## Interface & Configuration
No new CLI options or configuration keys.

## Expected Behaviour & Examples
- Artifact with NBSP only in its text: attribute operations succeed.
- Artifact with NBSP inside its attributes: the existing NBSP error remains and operations are blocked.
- Whether the NBSP in text still produces a diagnostic (e.g. a warning) is to be decided in planning.

## Constraints
- Existing NBSP detection for attributes must not regress.

## Follow-up Tasks
- Update documentation / README
- Add functional examples
