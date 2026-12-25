# Deferred Items — metamodel-and-artifact-location

**Date**: 2026-12-25
**Source spec**: docs/specs/metamodel-and-artifact-location.md
**Mode**: autoflow

## Summary

`Session.metamodel()` and `ArtifactView.location` (obsidian and text drivers) shipped, with docs and tests. Items without a source in the DSL or drivers (display names, ranges, columns), plus several non-blocking critique and review suggestions, were left out on purpose.

## Deferred Items

| ID | Origin | Priority | Item | Rationale / Next Step |
|----|--------|----------|------|-----------------------|
| D1 | Spec critique 🤔 P2 | High | `open_project` still reads the global config (`~/.config/syntagmax/config.toml`); the seed reported this as a reqviewer pain point | Out of scope here. Confirm with reqviewer whether `metamodel()` is enough; otherwise plan an option to skip the global config. |
| D2 | Seed / spec R11 | Medium | Display `name` for artifact types and range constraints | The DSL has neither. Needs a DSL change (out of scope); `schema_version` allows adding keys later. |
| D3 | Seed / spec | Low | Column positions in `location` | No driver computes columns. Add if an editor client needs sub-line precision (text driver blocks can share lines). |
| D4 | Spec critique 💡 P1 | Medium | Top-level `conditional` flag on attributes whose `mandatory` depends on a condition | Currently clients must inspect `rules`; documented in the reference. |
| D5 | Spec critique 🤔 P4 | Low | Several obsidian records sharing an `atype` expose only the first marker | Consider `markers: list[str]` if this case is real. |
| D6 | Spec critique 💡 E3 / review | Medium | `'location'` is a read token mixed into `capabilities()`; hosts using `caps == set()` as "not writable" will see `{'location'}` for `text` | Documented in CHANGELOG and reference. Consider a separate read/write split if hosts complain. |
| D7 | Spec critique 💡 E5 / review MEDIUM | Low | `TypedDict` types for `ArtifactView.location` and the metamodel export | Improves static typing for hosts; not required for JSON use. |
| D8 | Code review MEDIUM | Low | `content_end` includes a trailing whitespace-only line at EOF when no blank-line terminator follows | Strip whitespace-only trailing lines or document the behavior. |
| D9 | Code review LOW | Low | `test_metamodel_returns_fresh_dict` could also mutate nested lists through `Session.metamodel()` | Nested aliasing is already covered in `tests/test_metamodel_export.py`. |
| D10 | Task-level critique 💡 | Low | Remaining task-level recommendations (P1, E2-E4, T1-T6) | Mostly task-wording fixes; resolved during implementation or moot. See docs/critiques/metamodel-and-artifact-location.task-level.critique.md. |
| D11 | Code review (pre-existing) | Low | `ruff format --check` reports pre-existing formatting drift in `src/syntagmax/api.py`, `src/syntagmax/extractors/markdown.py` and others | Run a repo-wide `ruff format` in a separate change. |

## Suggested Follow-up

D1 (global-config isolation for embedding hosts) is the strongest candidate for the next seed, because it is the remaining half of the reqviewer problem. D2 and D3 should wait for a concrete client request.
