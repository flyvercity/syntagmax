---
generated-by: "Split Tasks"
source: docs/specs/simple-markdown-edit.md
generated-at: 2026-11-28T14:00:00Z
inputs-ready: false
completed: false
status: not-started
---

# Task 05: CLI-level tests for edit commands on simple-markdown

- [ ] **Completion**
- **Source spec**: `docs/specs/simple-markdown-edit.md`
- **Depends on**: `task-02-nbsp-simple-markdown.md`, `task-03-simple-markdown-extractor-edit-fixes.md`, `task-04-edit-gate-and-markers-notice.md`
- **Blocks**: `task-06-docs-and-changelog.md`
- **Parallelism**: Run sequentially after tasks 02-04.

## Objective
Add `CliRunner` tests that drive `rms edit attrs`, `rms edit identification` and `rms edit markers renumber` on a simple-markdown project and cover the NBSP interplay.

## Scope & Traceability
- **Requirements / acceptance criteria**: Requirements 1-7 and 9 (attribute operations succeed on a contents-only NBSP artifact).
- **Testing & risk strategy items**: Whole Testing & Risk Strategy for edit parity: add/del/replace/csv/dry-run, `--type field` error, other-driver message, identification incl. filename-derived IDs, formatting preservation, NBSP interplay.
- **Out of scope**: Production changes (fix in the owning task if a test exposes a bug).

## Implementation Guidance
- **Files to create or modify**:
  - `tests/test_cli_edit_simple_markdown.py` (new): helper builds a tmp project (`.syntagmax/config.toml` with `[[input]] driver = "simple-markdown"`, `atype = "REQ"`, optional metamodel) following `tests/test_cli_log_level.py::_make_project`; invoke `rms` with `CliRunner`, `['--cwd', str(project), '-f', '.syntagmax/config.toml', 'edit', 'attrs', ...]`, env isolated with `_isolated_env`.
- **Data/API/UI behaviour**: Assertions are on file contents after invocation and on `result.output`/exit code.
- **Established patterns to follow**: `tests/test_cli_log_level.py`, `tests/test_edit_attrs.py` project fixtures.
- **Constraints and non-goals**: Use `--no-git` where the pipeline would otherwise call git (see `Params` in existing tests). Do not rely on git behaviour that fails in this environment.

## Verification Requirements
- **Automated tests**: Cases: (1) add with default TBD, explicit value, and metamodel-driven add; (2) del; (3) replace; (4) `--csv` mapping with fallback literal; (5) `--dry-run` writes nothing and prints plan; (6) `--type field` -> error mentioning no inline fields; (7) obsidian-only message unchanged for a `markdown` driver section; (8) `edit identification --all` on a file with `id` in frontmatter (id updated) and a filename-derived ID not matching the schema (e.g. `my-feature.md`) -> `id` key inserted, file not renamed; (9) CRLF + comments + quote style + key order preserved after `edit attrs`; (10) contents-only NBSP artifact: `edit attrs` succeeds and the file is modified; frontmatter NBSP artifact is not extracted so nothing is changed; (11) `edit markers renumber --section <simple-md>` prints the not-applicable notice.
- **Manual / integration checks**: Review one resulting file by eye with `git diff --no-index`.
- **Risk coverage**: Edit parity and NBSP/edit interplay.
- **Demo command**: `uv run pytest tests/test_cli_edit_simple_markdown.py -q`
- **Expected result**: All pass.

## Handoff Notes
Note for the human (critique E4): under `--warnings-as-errors`, edits are written before the command exits non-zero; this is current framework behaviour and not changed here.
