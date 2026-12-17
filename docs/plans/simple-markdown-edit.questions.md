---
generated-by: "Plan Spec"
spec: docs/specs/simple-markdown-edit.md
generated-at: 2026-11-28T13:10:00Z
status: resolved
round: 1
---

# Plan Questionnaire: Simple Markdown Edit Parity and NBSP Warning

- **Seed(s)**: `docs/seed/simple-markdown-edit.md` (primary), `docs/seed/nbsp-in-text-not-blocking-attr-ops.md`
- **Refining notes**: Planned together because both touch the markdown extraction and edit path. Say so below if you prefer two separate specs.

Grounding:
- `edit attrs` (`edit_attrs.py`) rejects any driver other than `obsidian`; `edit markers` (`edit_markers.py`) does the same. `edit identification` (`edit.py`) warns "Driver does not support renumbering yet" for other drivers.
- `extractors/markdown.py` (line ~470) turns any NBSP anywhere in a requirement segment into an `ErrorBlock`, so the artifact is lost and the attribute operation cannot process it.
- `SimpleMarkdownExtractor` (`extractors/simple_markdown.py`) treats one file as one artifact with flat frontmatter and the body as `contents`.

## Round 1 — 2026-11-28

### Q1: Spec structure: one spec or two?
- **Why it matters**: NBSP handling lives in the Obsidian/markdown extractor; simple-markdown edit lives in the edit commands and the simple-markdown driver.
- **Recommended default**: One spec, two requirement groups, with the NBSP change as an earlier, independent task.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q1 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q1 -->

### Q2: Which edit commands get simple-markdown support?
- **Why it matters**: You answered "same as Obsidian". Obsidian supports `edit attrs` (add/del/replace), `edit identification` and `edit markers`. `edit markers` renumbers `[MARKER]` tags in text, which simple-markdown does not have.
- **Recommended default**: Support `edit attrs` (attribute type only; `field` target type has no meaning without inline markers) and `edit identification` (ID in frontmatter, and filename if the ID came from it). Explicitly mark `edit markers` as not applicable, with a clear error message.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q2 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q2 -->

### Q3: ID edits and filenames
- **Why it matters**: Without an `id` in frontmatter the ID is derived from the filename. Renumbering must decide whether to write an `id` key or rename the file.
- **Recommended default**: Write/update an `id` key in frontmatter; never rename files.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q3 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q3 -->

### Q4: Preserving file formatting
- **Why it matters**: Edits rewrite YAML frontmatter. Reordering keys or reformatting comments would create noisy diffs.
- **Recommended default**: Preserve key order, comments and body bytes exactly, reusing the existing `yaml_utils.py` approach used by the Obsidian edit path where possible.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q4 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q4 -->

### Q5: Where is NBSP checked?
- **Why it matters**: Today the check covers the whole segment, including the YAML attributes. You want NBSP in attributes to remain an error and NBSP in contents to become a warning.
- **Recommended default**: Check the YAML/attribute part separately. NBSP there stays an error (`ErrorBlock`). NBSP in contents logs a warning and the artifact is kept. Fields written inline (`edit attrs --type field`) count as attributes.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q5 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q5 -->

### Q6: NBSP in simple-markdown files
- **Why it matters**: The simple-markdown driver has no NBSP check today.
- **Recommended default**: No new NBSP check in simple-markdown; out of scope. (Warning on NBSP in contents applies to the Obsidian/markdown driver only.)
- **Status**: `answered`
- **Answer**:
    <!-- USER_INPUT_START:Q6 -->
    Applies to Simple Markdown as well
    <!-- USER_INPUT_END:Q6 -->

### Q7: NBSP warning wording and localization
- **Why it matters**: The current message is an error; the warning needs its own text in en and ru.
- **Recommended default**: `Non-breaking space (NBSP) detected in contents of requirement at line {line} in {file}`, with a Russian translation.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q7 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q7 -->

## Assumptions (applied if questions are left at their defaults)
- Q1: one spec covering both seeds.
- Q2: `edit attrs` and `edit identification` supported; `edit markers` rejected as not applicable.
- Q3: IDs written to frontmatter, files never renamed.
- Q4: formatting-preserving edits.
- Q5: NBSP in attributes remains an error; in contents becomes a warning.
- Q6: no NBSP check added to simple-markdown.
- Q7: new localized warning message.
