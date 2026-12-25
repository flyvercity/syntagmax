---
generated-by: "Handoff Critique --task-level"
generated-at: 2026-12-25T11:45:00+02:00
status: applied
target: ../specs/metamodel-and-artifact-location.md (+ ../tasks/metamodel-and-artifact-location/)
target-revision: 3a23dee
---

# Task-level critique: metamodel-and-artifact-location

> Auto-applied: only the Must-Address finding (E1) was applied. Recommendations and Questions are kept for human review.

## Executive Summary

The task set under `docs/tasks/metamodel-and-artifact-location/` is well-decomposed, traces cleanly to `docs/specs/metamodel-and-artifact-location.md` (R1–R18), and accurately incorporates the prior spec critique's Must-Address fixes (E1 `location_builder` collision in `ipynb.py`, E2 `IMPLICIT_TASK_METAMODEL` `'values'` vs `'allowed'`). Key example-project facts cited in Task 04 (`REQ-001` starting at line 9, `SRC-001` at `src/telemetry.py` lines 1–11, `SYS-004` sidecar, `example/simple-markdown-demo/.syntagmax/config.toml`) and Task 02 (`example/obsidian-driver` marker defaults, removing `[metamodel]` section) match the repository.

One **Must-Address** issue would fail at import time as written: Task 01 instructs importing `InputRecord` only under `TYPE_CHECKING` while annotating `metamodel_to_dict(..., input_records: Iterable[InputRecord] = ())` in `src/syntagmax/metamodel.py`, which does **not** use `from __future__ import annotations`. Several non-blocking task-level inaccuracies (misstated `tests/test_extractors.py` helper, ambiguous `NotebookLocation` `content_end` assertion, Task 03 demo command omitting its new test file, CRLF file-read nuance, and minor orchestration/metadata drift) should also be tightened before execution.

---

## Product Lens Findings

### P1 — `summary.md` integration probe is not self-contained
- **Severity:** 💡 Recommendation | **Category:** Verification / User Value
- **Ref:** `docs/tasks/metamodel-and-artifact-location/summary.md` ("Integration Checkpoint" item 3); `docs/specs/metamodel-and-artifact-location.md` (Background)
- **Detail:** `summary.md` instructs the integrator to "Re-run the probe from the spec Background and confirm blank-line and heading-terminated artifacts now report the inclusive end via `session.get(...).location`." However, the spec Background only summarizes the *results* of that probe—no probe script, input markdown, or command is checked into the repo or task files.
- **Suggestion:** Replace item 3 with a concrete one-liner or point directly to the new `tests/test_markdown_content_end.py` / `tests/test_api.py` multi-artifact test that reproduces those exact boundary cases.

### P2 — Task 04 does not verify non-empty `TASK` marker and `SRC`/`TEST` `null` markers in the end-to-end doc snippet check
- **Severity:** 🤔 Question | **Category:** User Value / Contract Clarity
- **Ref:** `docs/tasks/metamodel-and-artifact-location/task-05-docs-and-checks.md` (Manual / integration checks); `docs/tasks/metamodel-and-artifact-location/task-02-session-metamodel.md` (`test_metamodel_markers`)
- **Detail:** `example/obsidian-driver/.syntagmax/config.toml` has `SYS` and `REQ` obsidian records with no explicit `marker` (so both default to `atype`), plus `SRC`/`TEST` text records and an injected `TASK` type. None of the tests exercise an obsidian record where `marker` differs from `default_atype` (an explicit override in `config.toml`), so the API test only verifies the fallback case where `marker == atype`.
- **Suggestion:** Confirm whether `marker != atype` needs coverage in Task 02 (`test_metamodel_markers`), or rely on Task 01's `SimpleNamespace` unit test and note that explicitly.

---

## Engineering Lens Findings

### E1 — Task 01's `TYPE_CHECKING` annotation triggers `NameError` at import time in `src/syntagmax/metamodel.py`
- **Severity:** 🎯 Must-Address | **Category:** Failure Modes / Implementation Readiness
- **Ref:** `docs/tasks/metamodel-and-artifact-location/task-01-metamodel-serializer.md` (Implementation Guidance); `src/syntagmax/metamodel.py:1-15`
- **Detail:** Task 01 instructs:
  > `src/syntagmax/metamodel.py`: add `SCHEMA_VERSION = 1` and `metamodel_to_dict(metamodel: dict | None, input_records: Iterable[InputRecord] = ()) -> dict`. Import `InputRecord` only under `TYPE_CHECKING` to avoid a cycle with `config.py` (config imports metamodel).
  
  `src/syntagmax/metamodel.py` does **not** have `from __future__ import annotations` (nor does it import `TYPE_CHECKING` or `Iterable` yet). Without `from __future__ import annotations` or quoting `'InputRecord'` as a string forward reference (`Iterable['InputRecord']`), Python evaluates `Iterable[InputRecord]` at module import time and raises `NameError: name 'InputRecord' is not defined`.
- **Suggestion:** Explicitly specify either adding `from __future__ import annotations` at the top of `src/syntagmax/metamodel.py` or quoting the annotation as `Iterable['InputRecord']` (and importing `Iterable` from `collections.abc` and `TYPE_CHECKING` from `typing`).

### E2 — Task 04 omits the required `LineLocation` import in `src/syntagmax/api.py`
- **Severity:** 💡 Recommendation | **Category:** Implementation Readiness
- **Ref:** `docs/tasks/metamodel-and-artifact-location/task-04-location-view-capabilities.md` (Implementation Guidance); `src/syntagmax/api.py:12`
- **Detail:** `src/syntagmax/api.py:12` currently imports `from syntagmax.artifact import Artifact, ArtifactMap, Revision`. Task 04 instructs using `type(artifact.location) is LineLocation` in `Session._location_of` without listing `LineLocation` in the import change.
- **Suggestion:** Mention adding `LineLocation` to the existing import at `src/syntagmax/api.py:12`.

### E3 — Task 03's CRLF verification via `extract_blocks_from_file` will silently normalize line endings
- **Severity:** 💡 Recommendation | **Category:** Verification Readiness / Edge Cases
- **Ref:** `docs/tasks/metamodel-and-artifact-location/task-03-inclusive-end-line.md` (Verification Requirements); `src/syntagmax/extractors/markdown.py:915-917`
- **Detail:** `MarkdownExtractor.extract_blocks_from_file` calls `filepath.read_text(encoding='utf-8')`, which enables Python universal newlines and converts `\r\n` to `\n` before calling `_extract_blocks_from_markdown`. Testing CRLF through `extract_blocks_from_file` therefore never exercises `\r\n` segments in `content_end = start_line + segment.rstrip('\r\n').count('\n')`.
- **Suggestion:** State explicitly that the CRLF test must call `_extract_blocks_from_markdown` directly with a raw `'\r\n'` string (not via `extract_blocks_from_file`).

### E4 — Plugin/unknown-driver test in Task 04 lacks a concrete monkeypatch target
- **Severity:** 💡 Recommendation | **Category:** Verification Readiness
- **Ref:** `docs/tasks/metamodel-and-artifact-location/task-04-location-view-capabilities.md` (Verification Requirements); `src/syntagmax/extract.py:21-37`
- **Detail:** Task 04 leaves testing plugin-style drivers optional ("monkeypatch a stub artifact whose driver maps to such a class if feasible; otherwise assert the class default `Extractor.LOCATION_SUPPORT is False`"). In reality, `syntagmax.extract.EXTRACTORS` is a plain module dict read directly by `get_extractor_class`, so monkeypatching it via `monkeypatch.setitem(extract.EXTRACTORS, 'dummy', DummyExtractor)` is trivial and exercises the full `Session._location_of` guard.
- **Suggestion:** Specify `monkeypatch.setitem(extract.EXTRACTORS, ...)` directly so the negative path is actually tested end-to-end rather than falling back to a class-attribute assertion.

---

## Task-Level Findings

### T1 — Task 03 cites a nonexistent obsidian helper in `tests/test_extractors.py`
- **Severity:** 💡 Recommendation | **Category:** Codebase Grounding / Verification Readiness
- **Ref:** `docs/tasks/metamodel-and-artifact-location/task-03-inclusive-end-line.md` (Verification Requirements); `tests/test_extractors.py:36-37,80`; `tests/test_write_seam.py:30-46`
- **Detail:** Task 03 states: "build a `MarkdownExtractor` for an obsidian record the way `tests/test_extractors.py` does (follow its helper)." However, `tests/test_extractors.py` has no obsidian helper: its `input_record` fixture (`tests/test_extractors.py:36-37`) sets `driver='text'` and `default_atype='requirement'`, and `test_obsidian_extractor_basic` reuses that `driver='text'` record. The real obsidian helper pattern lives in `tests/test_write_seam.py:30-46` (`_make_config` and `_make_extractor`, which set `driver='obsidian'`, `default_atype='REQ'`, `marker='REQ'`).
- **Suggestion:** Point Task 03 to `_make_config` / `_make_extractor` in `tests/test_write_seam.py` instead of `tests/test_extractors.py`.

### T2 — Task 03's `NotebookLocation` assertion wording risks a false failure on `hasattr`
- **Severity:** 💡 Recommendation | **Category:** Verification Readiness / Ambiguity
- **Ref:** `docs/tasks/metamodel-and-artifact-location/task-03-inclusive-end-line.md` (Implementation Guidance & Verification Requirements)
- **Detail:** Task 03 says to assert that "`content_end` is not set on `NotebookLocation`." Because `NotebookLocation` inherits from `LineLocation` and `LineLocation.__init__` sets `self.content_end = content_end` (default `None`), every `NotebookLocation` instance will *have* the `content_end` attribute (with value `None`). An implementer interpreting "not set" as `assert not hasattr(loc, 'content_end')` will fail.
- **Suggestion:** Change the wording to `assert loc.content_end is None` (and `assert loc.loc_cell == expected_cell`).

### T3 — Task 03's demo command omits its new test file and existing write-seam suite
- **Severity:** 💡 Recommendation | **Category:** Verification Readiness
- **Ref:** `docs/tasks/metamodel-and-artifact-location/task-03-inclusive-end-line.md` (Demo command); `docs/tasks/metamodel-and-artifact-location/summary.md` (Coverage Map)
- **Detail:** Task 03's demo command is `uv run pytest tests/test_extractors.py tests/test_ipynb_extractor.py tests/test_marked_fragments.py tests/test_artifact.py -q`. It does not run `tests/test_markdown_content_end.py` (which `summary.md`'s Coverage Map names as the verification evidence for R13) or `tests/test_write_seam.py` (which guards `ObsidianExtractor.edit_artifact`/`delete_artifact` and `WRITE_CAPABILITIES`).
- **Suggestion:** Commit to creating `tests/test_markdown_content_end.py` (matching `summary.md`) and include both `tests/test_markdown_content_end.py` and `tests/test_write_seam.py` in Task 03's demo command.

### T4 — Task 03's write-seam regression placement conflicts with `summary.md`
- **Severity:** 💡 Recommendation | **Category:** Orchestration / Shared Files
- **Ref:** `docs/tasks/metamodel-and-artifact-location/task-03-inclusive-end-line.md` (Verification Requirements); `docs/tasks/metamodel-and-artifact-location/summary.md` (Dependencies & Parallel Work)
- **Detail:** `summary.md` unambiguously says "Task 03's write-seam regression goes into its own test file to avoid touching `tests/test_api.py`." Task 03 instead allows placing it in `tests/test_api.py` "only if task 04 is not editing it concurrently", and specifies using `edit (via Session)` (which would also collide with Task 02's edits to `tests/test_api.py`, not just Task 04's).
- **Suggestion:** Keep Task 03 completely out of `tests/test_api.py` by placing the blank-line write-seam regression in `tests/test_markdown_content_end.py` or `tests/test_write_seam.py`.

### T5 — Task 01's SPDX header reference points to a file with no SPDX header
- **Severity:** 💡 Recommendation | **Category:** Codebase Grounding / Conventions
- **Ref:** `docs/tasks/metamodel-and-artifact-location/task-01-metamodel-serializer.md` (Implementation Guidance); `tests/test_metamodel.py:1`; `tests/test_api.py:1-5`
- **Detail:** Task 01 says: "SPDX header on the new test file as in `tests/test_metamodel.py`." In reality, `tests/test_metamodel.py` starts directly with `from syntagmax.metamodel import load_metamodel` and has no SPDX header. `tests/test_api.py:1-5` and `tests/test_write_seam.py:1-4` are the test files that carry the SPDX/Author header.
- **Suggestion:** Update the reference to `tests/test_api.py` (or `tests/test_write_seam.py`).

### T6 — Minor parallelism & frontmatter inconsistency across `summary.md` and task files
- **Severity:** 💡 Recommendation | **Category:** Orchestration / Traceability
- **Ref:** `docs/tasks/metamodel-and-artifact-location/task-01-metamodel-serializer.md` (frontmatter & Parallelism); `docs/tasks/metamodel-and-artifact-location/summary.md` (Status & Dependencies)
- **Detail:**
  1. `task-01-metamodel-serializer.md` states `Parallelism: Safe with task-03-inclusive-end-line.md, task-04-location-view-capabilities.md` (file-disjoint, though `task-04` depends on `task-03` and shares `src/syntagmax/api.py` and `tests/test_api.py` with `task-02`), while `summary.md` lists only `{01, 03}` as a safe parallel group.
  2. All five task files carry `inputs-ready: false` in their frontmatter even though `summary.md` declares `Status: ready`.
- **Suggestion:** Align `inputs-ready` with `summary.md` (or explain what gate flips it) and clarify in `summary.md` that `{01, 03}` is the safe initial wave and `04` may overlap `02` only if `api.py`/`test_api.py` are serialized.

---

## Cross-Lens Insights

- **Hidden friction in Task 03's test setup (T1 × T2 × T3 × T4 × E3):** Taken together, Task 03's verification guidance contains four small codebase mismatches (`tests/test_extractors.py` helper, `hasattr` vs `is None`, missing files in demo command, CRLF via `extract_blocks_from_file`) plus an avoidable `tests/test_api.py` overlap with Tasks 02 and 04. Cleaning those up in one pass keeps the `{01, 03}` parallel wave truly isolated and guarantees the CRLF and `ipynb` tests actually prove what they claim.
- **Static vs runtime contract hygiene (E1 × E2):** Both `src/syntagmax/metamodel.py` and `src/syntagmax/api.py` are straightforward additions, but missing `from __future__ import annotations` (E1) is the single trap that causes an immediate `NameError` at import time when following Task 01 verbatim.

---

## Findings Summary Table

| ID | Lens | Severity | Category | Finding | Suggestion |
|----|------|----------|----------|---------|------------|
| P1 | Product | 💡 Recommendation | Verification / User Value | `summary.md` Integration Checkpoint says "re-run the probe from the spec Background", but no probe script is provided | Replace with a concrete command or point directly to the new multi-artifact test |
| P2 | Product | 🤔 Question | User Value / Contract Clarity | `example/obsidian-driver` only exercises default `marker == atype`, never an explicit `marker != atype` override | Confirm whether an explicit override test is needed in Task 02 or rely on Task 01 |
| E1 | Engineering | 🎯 Must-Address | Failure Modes / Readiness | Task 01 imports `InputRecord` only under `TYPE_CHECKING` in `src/syntagmax/metamodel.py`, which lacks `from __future__ import annotations`, causing `NameError` on import | Add `from __future__ import annotations` or quote `'InputRecord'` in the signature |
| E2 | Engineering | 💡 Recommendation | Implementation Readiness | Task 04 uses `LineLocation` in `src/syntagmax/api.py` without listing it in the import update at line 12 | Note adding `LineLocation` to `from syntagmax.artifact import ...` |
| E3 | Engineering | 💡 Recommendation | Verification Readiness | Calling `extract_blocks_from_file` on a CRLF file normalizes `\r\n` to `\n` via universal newlines, bypassing the CRLF path | Call `_extract_blocks_from_markdown` directly with raw `\r\n` text |
| E4 | Engineering | 💡 Recommendation | Verification Readiness | Task 04 leaves the plugin/unknown-driver test optional instead of monkeypatching `syntagmax.extract.EXTRACTORS` | Specify `monkeypatch.setitem(extract.EXTRACTORS, ...)` directly |
| T1 | Task-Level | 💡 Recommendation | Codebase Grounding | Task 03 points to `tests/test_extractors.py` for an obsidian helper, but its fixture uses `driver='text'` | Point to `_make_config`/`_make_extractor` in `tests/test_write_seam.py` |
| T2 | Task-Level | 💡 Recommendation | Verification Readiness | Task 03 says "`content_end` is not set on `NotebookLocation`", risking a failing `not hasattr(...)` check | Specify `assert loc.content_end is None` |
| T3 | Task-Level | 💡 Recommendation | Verification Readiness | Task 03's demo command omits `tests/test_markdown_content_end.py` and `tests/test_write_seam.py` | Add both files to Task 03's demo command |
| T4 | Task-Level | 💡 Recommendation | Orchestration / Shared Files | Task 03 optionally puts its write-seam regression in `tests/test_api.py`, contradicting `summary.md` and colliding with Tasks 02/04 | Put the regression in `tests/test_markdown_content_end.py` or `tests/test_write_seam.py` |
| T5 | Task-Level | 💡 Recommendation | Codebase Grounding | Task 01 cites `tests/test_metamodel.py` for the SPDX header, which has none | Cite `tests/test_api.py` or `tests/test_write_seam.py` instead |
| T6 | Task-Level | 💡 Recommendation | Orchestration / Traceability | All task files say `inputs-ready: false` while `summary.md` says `Status: ready`; parallelism line in Task 01 differs from `summary.md` | Reconcile frontmatter status and safe parallel wave wording |

---

## Verdict

**PROCEED WITH UPDATES**

The task split is grounded, minimal, and ready to execute with no architectural rethink needed. Fix **E1** (forward-reference/future-annotations in `src/syntagmax/metamodel.py`) before starting Task 01, and fold in the Task 03 verification clarifications (T1–T4, E3) so the `{01, 03}` parallel wave runs cleanly without rework.

