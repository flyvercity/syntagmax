# Deferred Items — simple-markdown-edit

**Date**: 2026-11-28
**Source spec**: docs/specs/simple-markdown-edit.md
**Mode**: autoflow

## Summary
`edit attrs` now works on `simple-markdown` sections, `edit markers --section` reports non-obsidian sections as not applicable, simple-markdown edits preserve CRLF and BOM, and NBSP in contents is a warning (attributes remain an error) for both drivers. Hardening of rarely used edit edge cases and a few policy questions were left for a human decision.

## Deferred Items

| ID | Origin | Priority | Item | Rationale / Next Step |
|----|--------|----------|------|-----------------------|
| D1 | Critique 🤔 P3 (docs/critiques/simple-markdown-edit.critique.md) | Medium | Should `edit identification` write an `id` key for a filename-derived ID that already matches the schema (e.g. `REQ-001.md`)? Currently it does not (no renumbering needed unless `--force`). | Needs a product decision; if yes, materialise missing `id` keys in `renumber_artifacts`. |
| D2 | Critique 🤔 P4 | Low | `edit markers --all` prints no notice for non-obsidian sections. Config validation already forbids `markers` on them, so nothing applicable is skipped. | Revisit only if a notice for all non-obsidian sections is wanted. |
| D3 | Critique 💡 E3 / Code Review MEDIUM | Medium | `SimpleMarkdownExtractor.update_artifact_attributes` `add` is case-sensitive (`Status` and `status` can both exist), `null`-valued frontmatter keys are treated as present by `add`, and reserved keys (`id`, `atype`, `contents`) are not guarded. | Make `add` case-insensitive as `del`/`replace` are; decide reserved-key policy. |
| D4 | Critique 💡 E3 / Code Review LOW | Low | `edit attrs -o del` on a frontmatter-less file writes an empty `---` block. | Skip writing when there is no frontmatter and nothing to delete. |
| D5 | Critique 💡 E4 | Low | Under `--warnings-as-errors`, edit commands write files and then exit non-zero (result-callback escalation). | Decide whether `edit` should abort before writing. |
| D6 | Code Review MEDIUM | Low | Obsidian NBSP split uses `segment.replace(contents, '', 1)` rather than inspecting parsed YAML/field parts; conservative fallback treats NBSP as an error when contents cannot be located. | Refactor to check parsed parts if mis-classification is ever observed. |
| D7 | Code Review LOW | Low | NBSP on the opening `---` fence line of a simple-markdown file falls through to the body warning. | Include the fence lines in the frontmatter check. |
| D8 | Critique 💡 P2/E5 | Low | Spec text for simple-markdown NBSP error says "in attributes of requirement" but the existing msgid text (no "attributes") is reused; spec parenthetical not corrected. | Correct the spec wording or add a distinct msgid. |

## Suggested Follow-up
D3 and D1 are candidates for the next iteration (small spec: "simple-markdown edit hardening").
