---
generated-by: "Split Tasks"
source: docs/specs/simple-markdown-edit.md
generated-at: 2026-11-28T14:00:00Z
inputs-ready: false
completed: false
status: not-started
---

# Task 06: Documentation, README and changelog

- [ ] **Completion**
- **Source spec**: `docs/specs/simple-markdown-edit.md`
- **Depends on**: `task-05-cli-tests-simple-markdown.md`
- **Blocks**: `None`
- **Parallelism**: Run last.

## Objective
Update README.md and docs/reference pages for simple-markdown edit support and the NBSP error/warning split, and add the CHANGELOG [Unreleased] entry.

## Scope & Traceability
- **Requirements / acceptance criteria**: Requirements 1-11 (documentation).
- **Testing & risk strategy items**: Documentation task from the spec Task Outline (README AND docs/reference).
- **Out of scope**: Version bump (done at finalize if needed per `.pin/versioning.md`).

## Implementation Guidance
- **Files to create or modify**:
  - `README.md` (about line 296: "Only the Obsidian driver is supported" for `edit attrs`): update to say obsidian and simple-markdown; mention `--type field` unsupported for simple-markdown and the `edit markers` notice.
  - `docs/reference/CLI.md` (CRLF file: edit byte-safely and preserve CRLF): edit attrs/identification/markers sections.
  - `docs/reference/` driver pages (`grep -rn "simple-markdown" docs/reference` to locate; likely `configuration.md` and the simple-markdown driver page) and `docs/reference/obsidian.md` for the NBSP error/warning split.
  - `CHANGELOG.md` `[Unreleased]`: Added (simple-markdown in `edit attrs`; NBSP in contents is now a warning), Fixed (CRLF/BOM preservation in simple-markdown edits; NBSP in YAML syntax position reported as NBSP error).
- **Data/API/UI behaviour**: Documentation only.
- **Established patterns to follow**: Existing doc style; British English, Oxford commas.
- **Constraints and non-goals**: Do not move or archive files in `docs/reference/`.

## Verification Requirements
- **Automated tests**: None (documentation); `uv run pytest tests -q` must remain at baseline.
- **Manual / integration checks**: Grep that no doc still claims `edit attrs` is Obsidian-only: `grep -rn "Only the Obsidian\|only the \"obsidian\"" README.md docs/reference`.
- **Risk coverage**: Discoverability and backwards compatibility (users may now see NBSP warnings instead of errors).
- **Demo command**: `grep -rn "Obsidian driver is supported" README.md docs/reference`
- **Expected result**: No stale claim remains; CHANGELOG entry present.

## Handoff Notes
Check `git diff --stat` shows CRLF files modified without whole-file line-ending churn.
