---
generated-by: "Gate Input"
source: docs/drafts/pr-186-description.md
generated-at: 2026-11-28T12:34:47Z
draft: false
consumed: true
consumed-at: 2026-11-28T13:30:00Z
---

# Seed: Edit Capabilities for the Simple Markdown Driver

## Intent
The `simple-markdown` driver currently reads artifacts only. Add edit capabilities so the project editing commands work on artifacts stored in simple-markdown files, as they do for the Obsidian driver.

## Interface & Configuration
No new CLI surface. Every editing capability the Obsidian driver supports (attribute add/del/replace, renumber, etc.) must also work for simple-markdown inputs. This extends the existing `simple-markdown-driver.seed.md`.

## Expected Behaviour & Examples
- Editing an attribute of a simple-markdown artifact updates the flat YAML frontmatter of its file.
- The markdown body and unrelated frontmatter keys are preserved.

## Constraints
- Consistent with the existing simple-markdown design (one file, one artifact, flat frontmatter, implicit ID from filename).

## Follow-up Tasks
- Update documentation / README
- Add functional examples
