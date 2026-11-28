---
generated-by: "Gate Input"
source: docs/drafts/pr-186-description.md
generated-at: 2026-11-28T12:34:47Z
draft: true
consumed: false
consumed-at:
---

# Seed: `date` Attribute Type in the Metamodel

## Intent
Allow metamodel attributes to be typed as dates, so date values are validated.

## Interface & Configuration
- New metamodel attribute type `date`, alongside the existing `string`, `integer`, `boolean`, `reference` and `enum`.
- Example rule: `attribute due is mandatory date`.

## Expected Behaviour & Examples
- Accepted: `YYYY-MM-DD`, optionally with a time component (e.g. `2026-11-28`, `2026-11-28T12:30:00`).
- Anything else is reported as a validation error.
- The exact accepted time format (separator, seconds, timezone) is to be decided in planning.

## Constraints
- Existing metamodels continue to work unchanged.

## Follow-up Tasks
- Update documentation / README
- Add functional examples
