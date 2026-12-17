---
status: applied
target: ../specs/simple-markdown-edit.md
target-revision: 1fab5e2
---

# Task-Level Critique Report: Simple Markdown Edit Parity and NBSP Warning

- **Target Specification:** [docs/specs/simple-markdown-edit.md](../specs/simple-markdown-edit.md)
- **Target Task Directory:** [docs/tasks/simple-markdown-edit/](../tasks/simple-markdown-edit/summary.md)
- **Target Revision:** `1fab5e2`
- **Pass:** Second critique pass (`--task-level`)
- **Date:** 2026-11-28
- **Verdict:** ⚠️ **PROCEED WITH UPDATES** *(1 Must-Address blocker in `task-04`; 3 Recommendations and 1 Question to tighten readiness)*

---

## Executive Summary

The specification ([docs/specs/simple-markdown-edit.md](../specs/simple-markdown-edit.md)) and its six split tasks ([docs/tasks/simple-markdown-edit/](../tasks/simple-markdown-edit/summary.md)) map all eleven requirements and all Testing & Risk Strategy items to concrete tasks, files, and verification commands. The Pass 1 blockers (`P1`, `E1`, `E2`) are addressed in `task-02`, `task-03`, and `task-06`, and the sequential/parallel constraints in `summary.md` (`{01, 04}` parallel; `01 -> 02 -> 03 -> 04 -> 05 -> 06` for shared files) prevent merge conflicts on `simple_markdown.py`, `messages.po`/`.mo`, and `tests/test_nbsp_handling.py`.

Grounding the tasks against the codebase reveals **one 🎯 Must-Address** defect in [task-04-edit-gate-and-markers-notice.md](../tasks/simple-markdown-edit/task-04-edit-gate-and-markers-notice.md): gating the `edit markers` non-obsidian notice on `record.markers` and falling through to the empty `target_records` check causes `edit markers renumber --section <simple-md>` to emit the red `"not found or has no markers configured"` error instead of (or in addition to) the not-applicable notice. Three 💡 Recommendations and one 🤔 Question are also recorded below.

---

## Product Lens Findings

### 1d. Edge Cases & User Experience
- **P1 (🤔 Question / Spec `Requirements 4, 6` & `summary.md` `Open Questions` — Deferred Pass 1 Ambiguities):**
  - **Association:** [docs/specs/simple-markdown-edit.md](../specs/simple-markdown-edit.md) (`Requirements 4, 6`), [summary.md](../tasks/simple-markdown-edit/summary.md) (`Open Questions`), [task-04-edit-gate-and-markers-notice.md](../tasks/simple-markdown-edit/task-04-edit-gate-and-markers-notice.md), [task-05-cli-tests-simple-markdown.md](../tasks/simple-markdown-edit/task-05-cli-tests-simple-markdown.md).
  - **Finding:** Four Pass 1 items (`P3`, `P4`, `E3`, `E4`) remain unresolved in `summary.md`:
    1. `P3`: `task-05` tests `edit identification --all` on a non-schema filename (`my-feature.md`), where `id` is inserted; a file named `REQ-001.md` without an `id` frontmatter key still receives no `id` key unless `--force` is passed.
    2. `P4`: `task-04` assumes `edit markers --all` emits the notice only for non-obsidian sections with `markers` configured.
    3. `E3`: Reserved keys (`id`, `atype`, `contents`) and `del` on no-frontmatter files remain unguarded in `SimpleMarkdownExtractor.update_artifact_attributes`.
    4. `E4`: `--warnings-as-errors` writes modified files before `WarningsAsErrorsHandler` raises `FatalError` in `process_result`.
  - **Suggestion:** Confirm whether these defaults are acceptable before finalizing, or adjust the corresponding task before implementation.

---

## Engineering Lens Findings

### 2b. Failure Mode Analysis & Implementation Readiness
- **E1 (🎯 Must-Address / `task-04-edit-gate-and-markers-notice.md` — `edit markers --section` on `simple-markdown` Falls Through to Error):**
  - **Association:** [task-04-edit-gate-and-markers-notice.md](../tasks/simple-markdown-edit/task-04-edit-gate-and-markers-notice.md) (`Implementation Guidance`), [task-05-cli-tests-simple-markdown.md](../tasks/simple-markdown-edit/task-05-cli-tests-simple-markdown.md) (`Verification Requirements`, case 11), [src/syntagmax/edit_markers.py](../../src/syntagmax/edit_markers.py) (`renumber_markers`, lines 104–115), and [docs/specs/simple-markdown-edit.md](../specs/simple-markdown-edit.md) (`Requirement 4`).
  - **Finding:** In `src/syntagmax/edit_markers.py` (lines 104–115), `renumber_markers` skips `if not record.markers: continue` before checking `if record.driver != 'obsidian': continue`, and then executes `if section and not target_records: pprint('[red]Error: Section ... not found or has no markers configured.[/red]')`. `task-04` instructs: *"before skipping a non-obsidian record, if `record.markers` is set and (`section` is None or `record.name == section`) print ..."*. That fails in two ways:
    1. A `simple-markdown` section does not configure `markers` in `config.toml` (`record.markers` is empty), so `if record.markers` skips it silently and triggers the red `"not found or has no markers configured"` error on `edit markers renumber --section <simple-md>` (breaking Requirement 4 and `task-05` case 11).
    2. Even if `record.markers` were set, `target_records` remains empty after the notice, so line 113 (`if section and not target_records:`) would still print the red error immediately after the yellow notice.
  - **Suggestion:** Update `task-04-edit-gate-and-markers-notice.md` (`Implementation Guidance`) so that when `section` is specified and matches a record with `record.driver != 'obsidian'`, `renumber_markers` prints the yellow not-applicable notice and returns immediately (regardless of `record.markers`). Keep the `record.markers` guard only for the `section is None` (`--all`) branch, and suppress the `"No input records with markers found."` fallback if a non-obsidian notice was already emitted.

- **E2 (💡 Recommendation / `task-02-nbsp-simple-markdown.md` & Spec `Proposed Solution` — Body Line Offset & Error Message Quote):**
  - **Association:** [task-02-nbsp-simple-markdown.md](../tasks/simple-markdown-edit/task-02-nbsp-simple-markdown.md) (`Implementation Guidance`), [docs/specs/simple-markdown-edit.md](../specs/simple-markdown-edit.md) (`Proposed Solution — NBSP split`), and [src/syntagmax/extractors/markdown.py](../../src/syntagmax/extractors/markdown.py) (line 471).
  - **Finding:**
    1. `task-02` suggests `use the match end of group 1 to find the body start` for `body_start` in `text.index('\xa0', body_start)`. `match.end(1)` is the end of the YAML block (before `\n---`), whereas `match.start(2)` (when `match and match.group(2) is not None`) is the exact start of `body`.
    2. Spec `Proposed Solution` quotes the existing attribute-NBSP message as `... in attributes of requirement at line {line} in {file}`, whereas the actual msgid in `src/syntagmax/extractors/markdown.py:471` and `messages.po:392/394` is `"Non-breaking space (NBSP) detected in requirement at line {line} in {file}"`. `task-02` already uses the exact existing msgid, so no translation break occurs, but the spec prose is slightly inaccurate.
  - **Suggestion:** In `task-02-nbsp-simple-markdown.md`, specify `body_start = match.start(2) if (match and match.group(2) is not None) else 0` (guarded by `if body and '\xa0' in body:`).

- **E3 (💡 Recommendation / `task-03-simple-markdown-extractor-edit-fixes.md` — `write_bytes` Encoding & BOM Caller Verification):**
  - **Association:** [task-03-simple-markdown-extractor-edit-fixes.md](../tasks/simple-markdown-edit/task-03-simple-markdown-extractor-edit-fixes.md) (`Implementation Guidance` & `Verification Requirements`).
  - **Finding:** `task-03` writes `filepath.write_bytes((BOM if had_bom else '') + text)` before noting `encoded utf-8`, which as written passes a `str` to `write_bytes`. Additionally, while `task-03` tests `update_artifacts` and `update_artifact_attributes` for CRLF and BOM, `Verification Requirements` only explicitly asserts `re.search(r"(?<!\r)\n", out)` on `update_artifacts` and does not explicitly assert both CRLF and BOM preservation on `update_artifact_attributes`.
  - **Suggestion:** Clarify `filepath.write_bytes((('\ufeff' if had_bom else '') + text).encode('utf-8'))` in `task-03` and add explicit CRLF + BOM assertions for `update_artifact_attributes` in `tests/test_simple_markdown_editing.py`.

### 2e. Verification & Documentation Readiness
- **E4 (💡 Recommendation / `task-06-docs-and-changelog.md` — Stale `configuration.md` Wording & Verification Grep):**
  - **Association:** [task-06-docs-and-changelog.md](../tasks/simple-markdown-edit/task-06-docs-and-changelog.md) (`Implementation Guidance` & `Verification Requirements`), [docs/reference/configuration.md](../reference/configuration.md) (line 335).
  - **Finding:** `docs/reference/configuration.md` (line 335) states *"designed for a future `simple-markdown` driver"*, and `docs/reference/CLI.md` (line 539) states *"Only the Obsidian driver is supported."* `task-06`'s `Demo command` (`grep -rn "Obsidian driver is supported" README.md docs/reference`) catches `README.md:296` and `docs/reference/CLI.md:539`, but omits `only the "obsidian"` and `future simple-markdown` checks.
  - **Suggestion:** In `task-06-docs-and-changelog.md`, also update `docs/reference/configuration.md:335` if appropriate and include `only the "obsidian"` in the demo grep command.

---

## Cross-Lens Insights

- **X1 (🎯 Must-Address / `task-04` × `task-05` — `edit markers` Contract Alignment):**
  `task-05` case 11 explicitly tests `edit markers renumber --section <simple-md>` for the not-applicable notice, yet `task-04`'s `record.markers` guard and missing early `return` would cause that exact CLI test to fail. Fixing `task-04` aligns implementation readiness with the end-to-end verification in `task-05`.

---

## Findings Summary Table

| ID | Lens | Severity | Category | Target | Finding | Suggestion |
|----|------|----------|----------|--------|---------|------------|
| E1 | Engineering | 🎯 | Implementation Readiness | `task-04-edit-gate-and-markers-notice.md` | `renumber_markers` gates non-obsidian notice on `record.markers` and falls through to `"not found or has no markers configured"` when `--section <simple-md>` is targeted | When `section` matches a non-obsidian record, emit the notice and `return` immediately regardless of `record.markers`; keep `record.markers` guard only for `--all` |
| E2 | Engineering | 💡 | Implementation Readiness | `task-02-nbsp-simple-markdown.md`, Spec `Proposed Solution` | `body_start` uses `match.end(1)` instead of `match.start(2)`; spec prose misquotes the existing NBSP attribute msgid | Use `match.start(2)` when `match and match.group(2) is not None` (else `0`) for `body_start` |
| E3 | Engineering | 💡 | Verification Readiness | `task-03-simple-markdown-extractor-edit-fixes.md` | `write_bytes` pseudocode omits `.encode('utf-8')`; CRLF+BOM assertions focus on `update_artifacts` | Clarify `.encode('utf-8')` and add explicit CRLF+BOM assertions for `update_artifact_attributes` |
| E4 | Engineering | 💡 | Documentation | `task-06-docs-and-changelog.md` | `docs/reference/configuration.md:335` says `future simple-markdown driver`; demo grep omits `only the "obsidian"` | Update stale wording and broaden the demo grep command |
| P1 | Product | 🤔 | Edge Cases & UX | `summary.md`, Spec `Reqs 4, 6` | Pass 1 deferred questions (`P3`, `P4`, `E3`, `E4`) remain open in `summary.md` | Confirm defaults or adjust tasks before finalizing |
