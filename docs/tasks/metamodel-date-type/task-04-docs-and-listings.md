---
generated-by: "Split Tasks"
source: docs/specs/metamodel-date-type.md
generated-at: 2026-11-28T14:00:00Z
inputs-ready: false
completed: false
status: not-started
---

# Task 04: Document `date` and update type listings

- [ ] **Completion**
- **Source spec**: `docs/specs/metamodel-date-type.md`
- **Depends on**: `None`
- **Blocks**: `None`
- **Parallelism**: Safe with tasks 01 and 03; touches docs/assets only

## Objective
Mention the `date` type everywhere attribute types are listed.

## Scope & Traceability
- **Requirements / acceptance criteria**: Req 8
- **Testing & risk strategy items**: Documentation / type-listing coverage.
- **Out of scope**: CHANGELOG entry and README feature text (handled by Finalize); `schema` command and MCP server do not list attribute types (checked in the critique), so nothing to change there.

## Implementation Guidance
- **Files to create or modify**:
  - `docs/reference/metamodel.md` (Types list, after `integer`): `date`: accepted formats, examples (`2026-11-28`, `2026-11-28T12:30:00+03:00`), rejected forms (`2026`, `20261128`, `2026-W48`, `28/11/2026`), whitespace not trimmed, validation only; add a `date` attribute (e.g. `attribute due is optional date`) to an example block if natural.
  - `docs/reference/internal.md` "Supported Attribute Types" table: add `| \`date\` | \`date\` | ISO-8601 via isoparse; \`YYYY-MM-DD\` prefix required |`.
  - `assets/notepadplusplus/syntagmax.xml`: add `date` to `Words3` (`string integer date boolean reference enum`).
  - `README.md` Metamodel DSL: no change needed unless it lists types (it does not enumerate them; verify with grep).
- **Data/API/UI behaviour**: Docs only.
- **Established patterns to follow**: Table and bullet formats already in each file.
- **Constraints and non-goals**: Never move files from `docs/reference/`.

## Verification Requirements
- **Automated tests**: None (documentation).
- **Manual / integration checks**: `grep -rn "integer" docs/reference README.md assets src/syntagmax --include=*.md --include=*.xml` and confirm every type listing mentions `date` (also check `src/syntagmax/edit_markers.py`, `docs/reference/CLI.md` hits are not type lists).
- **Risk coverage**: Req 8.
- **Demo command**: `grep -n "date" docs/reference/metamodel.md docs/reference/internal.md assets/notepadplusplus/syntagmax.xml`
- **Expected result**: Matches in all three files.

## Handoff Notes
Strictness wording must match task 02 behaviour exactly.
