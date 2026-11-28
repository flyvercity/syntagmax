---
generated-by: "Split Tasks"
source: docs/specs/simple-markdown-edit.md
generated-at: 2026-11-28T14:00:00Z
inputs-ready: false
completed: false
status: done
---

# Task 04: Enable simple-markdown in `edit attrs`, reject `--type field`, add the `edit markers` notice

- [x] **Completion**
- **Source spec**: `docs/specs/simple-markdown-edit.md`
- **Depends on**: `task-03-simple-markdown-extractor-edit-fixes.md`
- **Blocks**: `task-05-cli-tests-simple-markdown.md`
- **Parallelism**: Safe with task 01 only; sequential with 02 and 03 because tasks 05 relies on all three.

## Objective
Replace the obsidian-only gate in `manipulate_attributes` with a driver capability set, reject `field` for simple-markdown, and report non-obsidian sections as not applicable in `edit markers`.

## Scope & Traceability
- **Requirements / acceptance criteria**: Requirements 1, 2, 3, 4, 6, 7.
- **Testing & risk strategy items**: Non-supported drivers keep their message; `--type field` on simple-markdown fails clearly; `edit markers` notice.
- **Out of scope**: Documentation (task 06); reserved-key or no-frontmatter hardening.

## Implementation Guidance
- **Files to create or modify**:
  - `src/syntagmax/edit_attrs.py` (`manipulate_attributes`, check at about line 114): define module constant `_ATTR_EDIT_DRIVERS = ('obsidian', 'simple-markdown')`. If `driver not in _ATTR_EDIT_DRIVERS` raise the existing `FatalError` (update the text to list supported drivers: `Only the "obsidian" and "simple-markdown" drivers are supported for attribute manipulation.`; keep the prefix `Section "{section}" uses driver "{driver}".`). If `driver == 'simple-markdown' and target_type == 'field'` raise `FatalError('Section "{section}" uses driver "simple-markdown", which has no inline fields. Use --type attr.')`. `_artifact_has_attr` already falls back to the fields dict for non-Markdown artifacts; no change needed (verify).
  - `src/syntagmax/edit_markers.py` (`renumber_markers`, record selection loop at about line 97): before skipping a non-obsidian record, if `record.markers` is set and (`section` is None or `record.name == section`) print `pprint(f'[yellow]Section "{record.name}" uses driver "{record.driver}"; marker renumbering is only applicable to the "obsidian" driver, skipping.[/yellow]')`. A targeted `--section` that names a non-obsidian section must print the notice and then `return` immediately, so that the later `if section and not target_records:` branch does not also print the red "not found or has no markers configured" error. Because simple-markdown sections normally have no `markers` configured, the notice for a targeted `--section` must not be conditioned on `record.markers` (condition it on `record.name == section` and `driver != 'obsidian'`); for `--all`, keep the `record.markers` condition. Exit code stays 0, consistent with existing behaviour. Assumption (critique P4, unresolved for the human): `--all` emits the notice only for non-obsidian sections that have markers configured, to avoid noise.
  - Update the existing `tests/test_edit_attrs.py::test_non_obsidian_driver_raises` expectations if they match the old message text.
- **Data/API/UI behaviour**: No change to CLI option definitions in `cli_edit.py`. `edit identification` needs no code change (it calls `update_artifacts` on any extractor that has it) - verified in task 05.
- **Established patterns to follow**: FatalError usage in `edit_attrs.py`; `pprint` yellow notices in `edit_markers.py`.
- **Constraints and non-goals**: Do not add new drivers to the marker flow.

## Verification Requirements
- **Automated tests**: `tests/test_edit_attrs.py`: simple-markdown section accepted (add), `--type field` raises FatalError with the "no inline fields" text, `markdown`/`ipynb` driver still raises the unsupported-driver FatalError. `tests/test_edit_markers.py`: non-obsidian section with `markers` gets the notice (capture with `capsys` or the project pprint console), no files changed.
- **Manual / integration checks**: Run `uv run syntagmax edit attrs -s <simple-md-section> -n status -l draft --dry-run` on a temp project.
- **Risk coverage**: Driver gate regression; markers silent skip.
- **Demo command**: `uv run pytest tests/test_edit_attrs.py tests/test_edit_markers.py -q`
- **Expected result**: All pass.

## Handoff Notes
The CLI behaviour (exit codes through `rms`) is verified end-to-end in task 05.

## Implementation Notes
- `edit markers --all` emits no notice for non-obsidian sections: config validation already rejects `markers` on non-obsidian drivers (`syntagmax.errors.FatalError: ... markers are only supported for the obsidian driver`), so no applicable section is skipped. Only a targeted `--section` prints the notice (then returns).
