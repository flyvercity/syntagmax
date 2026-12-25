---
generated-by: "Handoff Critique"
generated-at: 2026-12-25T11:20:00+02:00
status: applied
target: ../specs/metamodel-and-artifact-location.md
target-revision: 599d6a9
---

# Critique: metamodel-and-artifact-location (specification level)

> Auto-applied: only Must-Address findings (E1, E2) were folded into the spec. Recommendations and Questions are kept for human review.

## Executive Summary

The spec (`docs/specs/metamodel-and-artifact-location.md`) is well-scoped and accurately grounded in the repository: it rightly drops seed items with no DSL/driver backing (`name`, numeric ranges, column offsets, single-object `parent`) and leaves `LineLocation.loc_lines` untouched so the existing write seam and diagnostics are preserved.

Two concrete codebase mismatches **block implementation** if unaddressed:

1. **Silent `NotebookLocation.loc_cell` corruption** in `src/syntagmax/extractors/ipynb.py:37`, where `location_builder(start, end, ci=cell_idx)` already uses its 3rd positional parameter for the cell index—not `content_end`.
2. **Metamodel schema mismatch for injected `TASK` types** in `src/syntagmax/tasks.py:19-25`, where `IMPLICIT_TASK_METAMODEL` stores enum options under `'values'` instead of `'allowed'`, even though `example/obsidian-driver/.syntagmax/config.toml:44` already has `tasks_enabled = true`.

Several non-blocking product and engineering gaps also warrant tightening before splitting into tasks (conditional `mandatory` footgun, read/write capability mixing, CRLF stripping in `content_end`, and unaddressed global-config friction from the seed).

---

## Product Lens Findings

### P1 — Conditional `mandatory: true` summary misleads simple form clients
- **Severity:** 💡 Recommendation | **Category:** User Value / Edge Cases
- **Ref:** Spec Requirements R6–R7; Proposed Solution ("flat summary fields"); `example/obsidian-driver/.syntagmax/project.syntagmax:25`
- **Detail:** For `attribute justification is mandatory string if derived`, the flat summary emits `"mandatory": true` with no top-level flag indicating that the requirement is conditional. A simple forms plugin that reads `attr["mandatory"]` without checking for the optional `rules` key will render `justification` as unconditionally required even when `derived == false`.
- **Suggestion:** Add a boolean `conditional: true` (or `mandatory_when: "conditional"`) field on the summary when any rule has a `condition`, or document explicitly in R6/R7 and `docs/reference/embedding-api.md` that clients must inspect `rules` before treating `mandatory: true` as unconditional.

### P2 — Unaddressed seed pain point: global config coupling & temp-folder friction
- **Severity:** 🤔 Question | **Category:** Problem Validation
- **Ref:** Seed Problem paragraph 2; Spec Requirements Out of Scope; `src/syntagmax/config.py:293-303`
- **Detail:** The seed notes that `reqviewer` read `config.toml` directly because opening a project via the API "needs a temporary folder with two files and reads the global config." The spec removes the need to parse `project.syntagmax`, but `open_project()` still invokes `Config._read_config`, which loads `~/.config/syntagmax/config.toml` (or `SYNTAGMAX_HOME`). The spec neither addresses this nor explicitly places it out of scope.
- **Suggestion:** Explicitly note in "Out of scope" that isolating `open_project` from global config is separate work (or confirm with `reqviewer` maintainers that `Session.metamodel()` alone is sufficient to retire their `config.toml` workaround).

### P3 — Reference attributes provide no link to valid target types
- **Severity:** 💡 Recommendation | **Category:** User Value / Alternatives
- **Ref:** Spec Requirements R5, R8; `example/obsidian-driver/.syntagmax/project.syntagmax:17,23,27`; `src/syntagmax/metamodel.lark:18`
- **Detail:** The spec correctly notes that `type_reference` carries no target type name in the DSL. However, a forms plugin building a picker for `parent` (`to_parent: true`) must correlate `to_parent: true` with `parents[].atype` on its own, and the spec never states whether `to_parent: true` means "targets are listed in `parents`" (nor explains how non-parent references like `related` should be populated).
- **Suggestion:** Add a single normative sentence in `docs/reference/embedding-api.md` clarifying the relationship between `to_parent: true` and `parents[].atype`, and note that non-parent `reference` attributes have no DSL-constrained target list.

### P4 — Single `marker` drops aliases when multiple obsidian records share an `atype`
- **Severity:** 🤔 Question | **Category:** Edge Cases
- **Ref:** Spec Requirements R3; Proposed Solution; Resolved Decisions D4; `src/syntagmax/config.py:423`
- **Detail:** Spec Background correctly observes that several `InputRecord`s can share an `atype`. Picking "the marker of the first `obsidian` input record whose `default_atype` equals the type" silently hides any second `obsidian` marker for that `atype` (e.g., two records with `atype = "REQ"` using markers `REQ` and `FR`). Also, `marker` is already defaulted to `default_atype` in `config.py:423`, so for `obsidian` records it is never actually absent.
- **Suggestion:** Confirm whether multiple `obsidian` records per `atype` are a realistic case; if so, consider exposing `markers: list[str]` (or keeping `marker` and documenting first-match precedence as intentional).

### P5 — No concrete success metric or client-compatibility check
- **Severity:** 💡 Recommendation | **Category:** Success Measurement
- **Ref:** Spec Requirements R1–R18; Testing & Risk Strategy
- **Detail:** Acceptance criteria verify internal unit behavior on `example/obsidian-driver`, not that either named consumer (`reqviewer` or the Obsidian forms plugin) can drop its workaround using the emitted contract. Similarly, ID `schema` strings (R5) expose raw DSL placeholders (`{atype}`, `{num:N}` from `src/syntagmax/metamodel.lark:32`) with no documented contract for consumers.
- **Suggestion:** Document the `id` placeholder grammar in `docs/reference/embedding-api.md` and add one contract-check criterion confirming that the emitted payload covers the fields required by the forms plugin and `reqviewer`.

---

## Engineering Lens Findings

### E1 — `location_builder` 3rd positional arg silently corrupts `NotebookLocation.loc_cell`
- **Severity:** 🎯 Must-Address | **Category:** Failure Modes / Back-Compat
- **Ref:** Spec Proposed Solution ("Location"); `src/syntagmax/extractors/markdown.py:837-839`; `src/syntagmax/extractors/ipynb.py:37-38`
- **Detail:** The spec states:
  > The `location_builder` callback gains a third optional parameter (default keeps the ipynb call valid). `NotebookLocation` never sets it and is reported as `None`.
  
  In reality, `IPynbExtractor.extract_blocks_from_file` (`src/syntagmax/extractors/ipynb.py:37-38`) defines:
  ```python
  def location_builder(start, end, ci=cell_idx):
      return NotebookLocation(loc_file=loc_file, loc_lines=(start, end), loc_cell=ci)
  ```
  The 3rd positional slot is already occupied by `ci=cell_idx`! Calling `location_builder(start_line, end_line, content_end)` from `MarkdownExtractor._process_segment` will bind `content_end` to `ci`, silently overwriting every notebook artifact's cell index with a line number and corrupting `NotebookLocation.__str__` and notebook diagnostics.
- **Suggestion:** Pass `content_end` as a **keyword-only** parameter (e.g., `location_builder(start_line, end_line, content_end=content_end)`) and update the default builder in `markdown.py:837` and `ipynb.py:37` (`def location_builder(start, end, content_end=None, ci=cell_idx):`), **or** set `loc.content_end = content_end` inside `MarkdownExtractor._process_segment` only when `type(loc) is LineLocation` (leaving `location_builder`'s signature completely unchanged). The second option is smaller and avoids breaking third-party subclasses overriding `location_builder`.

### E2 — `IMPLICIT_TASK_METAMODEL` uses `'values'`, not `'allowed'`, and lacks `id_rule`/`condition`
- **Severity:** 🎯 Must-Address | **Category:** Failure Modes / Dependencies
- **Ref:** Spec Background; Testing & Risk Strategy; `src/syntagmax/tasks.py:19-25`; `src/syntagmax/metamodel.py:160,191`; `example/obsidian-driver/.syntagmax/config.toml:44`
- **Detail:** Spec Background asserts that `type_info` for enums is `{'type': 'enum', 'allowed': [...]}` and that rules always have `id_rule` and `condition`. However, `IMPLICIT_TASK_METAMODEL` (`src/syntagmax/tasks.py:19-25`) defines:
  ```python
  IMPLICIT_TASK_METAMODEL = {
      'attributes': {
          'id': [{'presence': 'mandatory', 'multiple': False, 'type_info': {'type': 'string'}}],
          'contents': [{'presence': 'mandatory', 'multiple': False, 'type_info': {'type': 'string'}}],
          'status': [{'presence': 'mandatory', 'multiple': False, 'type_info': {'type': 'enum', 'values': ['open', 'closed']}}],
      }
  }
  ```
  It uses `'values'` instead of `'allowed'`, and omits `'artifact_name'`, `'id_rule'`, and `'condition'`. Moreover, `example/obsidian-driver/.syntagmax/config.toml:44` already sets `tasks_enabled = true`, so `TASK` is always injected in that fixture even without `Options(tasks=True)`. A serializer reading `type_info['allowed']` will raise `KeyError` on the example project itself; reading `.get('allowed', [])` will silently emit `"values": []` for `TASK.status`.
- **Suggestion:** Specify in the serializer contract that enum options are read as `type_info.get('allowed', type_info.get('values', []))` (or normalize `IMPLICIT_TASK_METAMODEL` to use `'allowed'` and check callers of `tasks.py` for any dependence on `'values'`), use `.get('condition')` / `isinstance(rules, dict)` defensively (matching `metamodel.py:191`), and add an explicit test asserting `TASK.status.values == ['open', 'closed']` on `example/obsidian-driver`.

### E3 — Mixing `'location'` into `capabilities()` breaks the write-capability contract
- **Severity:** 💡 Recommendation | **Category:** Back-Compat / Architecture
- **Ref:** Spec Requirements R15; Proposed Solution; `src/syntagmax/extractors/extractor.py:22-24`; `src/syntagmax/api.py:591-608`; `tests/test_api.py:390,393,402-403`
- **Detail:** `Extractor.WRITE_CAPABILITIES` is documented as "Write operations supported by this driver ('edit', 'create', 'delete')" (`extractor.py:22`). `tests/test_api.py:390-403` asserts exact equality (`{'edit', 'create', 'delete'}` for `obsidian`, `set()` for `text`). Returning `{'location'}` for `text` means any existing host checking `bool(session.capabilities('text'))` to detect writability will now misclassify `text` as writable.
- **Suggestion:** Either accept and call out this semantic change explicitly as a breaking contract update in `CHANGELOG.md` (with a migration note for hosts checking truthiness or equality), or expose a separate `location_support` / `read_capabilities` helper (e.g., keep `WRITE_CAPABILITIES` pure and clarify `capabilities()` returns read + write tokens).

### E4 — `segment.rstrip('\n')` mishandles CRLF inputs when computing `content_end`
- **Severity:** 💡 Recommendation | **Category:** Failure Modes / Edge Cases
- **Ref:** Spec Proposed Solution ("Location"); `src/syntagmax/extractors/markdown.py:868-875`
- **Detail:** The spec computes `content_end = start_line + segment.rstrip('\n').count('\n')`. Although `extract_blocks_from_file` reads with universal newlines, `_extract_blocks_from_markdown` accepts raw `str` directly (used by unit tests and `IPynbExtractor`). On a CRLF segment like `"[REQ]\r\nbody\r\n\r\n"`, `rstrip('\n')` yields `"[REQ]\r\nbody\r\n\r"`, leaving the trailing blank line's `\n` intact and returning `content_end` off by one.
- **Suggestion:** Use `segment.rstrip('\r\n')` instead of `segment.rstrip('\n')`, and add a CRLF test case to the per-terminator matrix.

### E5 — `ArtifactView.location` is an untyped `dict`, diverging from facade conventions
- **Severity:** 💡 Recommendation | **Category:** Architecture / Maintainability
- **Ref:** Spec Requirements R12; `src/syntagmax/api.py:42-81,183-186`
- **Detail:** Every other structured public projection in `syntagmax.api` (`ArtifactView`, `Diagnostic`, `AnalysisResult`, `TraceResult`, `PublishResult`, `Revision`) is a `@dataclass`, and `ArtifactView`'s docstring (`api.py:45-46`) notes "Serialisation is the host's responsibility." Additionally, `Diagnostic.location` is a formatted string (`'REQ/REQ-099.md:3-13'`), while `ArtifactView.location` will be a `dict | None`.
- **Suggestion:** Consider a frozen `@dataclass` `ArtifactLocation(file: str, start_line: int, end_line: int)` (matching `Revision`/`ParentLink`) or, if a `dict` is required for zero-conversion JSON consumption by the host, type it with a `TypedDict` (`LocationDict`) so static type-checkers catch key typos.

### E6 — `_to_view` driver capability lookup edge case (`artifact.record is None`)
- **Severity:** 💡 Recommendation | **Category:** Failure Modes / Performance
- **Ref:** Spec Proposed Solution ("Location"); `src/syntagmax/api.py:303-318,487`; `src/syntagmax/artifact.py:86-87`
- **Detail:** `Session._to_view` proposes checking `LOCATION_SUPPORT` on the artifact's extractor class. Calling `get_extractor_class` inside `_to_view` runs once per artifact on `query()`/`search()` (minor overhead for large projects), and `artifact.record` can be `None` (already guarded in `_extractor_for_artifact` at `api.py:487`).
- **Suggestion:** Guard `artifact.record.name if artifact.record else artifact.driver` when resolving the extractor class, and check `LOCATION_SUPPORT` once per driver (e.g., via a small local cache in `Session` or per `query`/`search` call).

### E7 — `Session.metamodel()` reads mutable `self._config.metamodel` without mentioning lock/mutation invariant
- **Severity:** 💡 Recommendation | **Category:** Operational Readiness / Security
- **Ref:** Spec Requirements R10; `src/syntagmax/config.py:404-410`
- **Detail:** R10 guarantees `Session.metamodel()` takes no lock and returns a fresh dict so callers cannot mutate `self._config.metamodel`. That is safe as long as `Config.metamodel` is never mutated after `Config.__init__` (currently true: `inject_task_metamodel` runs during `_read_config` at `config.py:407-410`). However, no test verifies that `metamodel_to_dict` deep-copies nested lists (`values`, `custom_values.true`, `custom_values.false`) and condition dicts.
- **Suggestion:** Extend the no-aliasing test to mutate nested lists (`values`, `custom_values['true']`) and `condition` dicts as well as top-level keys, and verify subsequent calls return unmodified data.

### E8 — `TextExtractor` `end_line` claim verified accurate
- **Severity:** 💡 Recommendation | **Category:** Verification Note (no action required unless edge cases arise)
- **Ref:** Spec Proposed Solution ("Location"); `src/syntagmax/extractors/text.py:153-157`
- **Detail:** Confirmed against `text.py:153-157`: `segment_end = end_pos + len('>]')` contains no trailing newline, so `text.count('\n', 0, segment_end) + 1` is already the inclusive 1-based line of `>]`.
- **Suggestion:** Keep as-is; include at least one multi-line `text`-driver artifact test to lock this in.

---

## Cross-Lens Insights

- **Hidden coupling between `TASK` injection and the primary fixture (E2 × P5):** Because `example/obsidian-driver/.syntagmax/config.toml:44` already sets `tasks_enabled = true`, the example fixture is a great end-to-end test for both declared and injected types—but only if the serializer and tests explicitly verify `TASK.status.values == ['open', 'closed']` instead of merely checking `json.dumps` succeeds.
- **Contract clarity over minimalism for form clients (P1, P3, P5 × E5):** Dropping unsupported DSL features (`name`, ranges, columns) keeps the contract honest, yet leaving implicit conventions undocumented (`mandatory: true` when conditional, `to_parent: true` → `parents[].atype`, `id` placeholder grammar, untyped `dict` location) pushes guessing back onto the exact clients (`reqviewer` and the Obsidian forms plugin) the feature exists to decouple.
- **Preserving `loc_lines` is the right boundary (E1 × E4):** Keeping `loc_lines` untouched protects the write seam and diagnostics. Passing `content_end` without changing `location_builder`'s positional signature (E1) makes that isolation complete and prevents an unrelated `ipynb` regression.

---

## Findings Summary Table

| ID | Lens | Severity | Category | Finding | Suggestion |
|----|------|----------|----------|---------|------------|
| P1 | Product | 💡 Recommendation | User Value / Edge Cases | Flat `mandatory: true` summary hides conditional rules from simple form clients | Add a `conditional` flag on summary or explicitly require checking `rules` in docs |
| P2 | Product | 🤔 Question | Problem Validation | Seed complains about global config coupling in `open_project`; spec neither fixes nor excludes it | Put global-config isolation explicitly in Out of scope or confirm `metamodel()` suffices for `reqviewer` |
| P3 | Product | 💡 Recommendation | User Value / Alternatives | `reference` attributes carry no target type list linking `to_parent: true` to `parents[].atype` | Document the `to_parent` ↔ `parents` relationship and unconstrained non-parent references |
| P4 | Product | 🤔 Question | Edge Cases | Single `marker` drops aliases if multiple `obsidian` records share an `atype` | Confirm single-marker assumption or document first-match precedence / expose `markers` |
| P5 | Product | 💡 Recommendation | Success Measurement | No documented `id` schema placeholder grammar or client-readiness check | Document `{atype}`/`{num}` grammar and add a consumer-field coverage criterion |
| E1 | Engineering | 🎯 Must-Address | Failure Modes / Back-Compat | `ipynb.py:37` uses 3rd positional arg of `location_builder` for `ci=cell_idx`, which `content_end` would silently overwrite | Set `content_end` directly on `LineLocation` (exact type check) or pass `content_end` as keyword-only |
| E2 | Engineering | 🎯 Must-Address | Failure Modes / Dependencies | `IMPLICIT_TASK_METAMODEL` (`tasks.py:19-25`) uses `'values'` instead of `'allowed'` and omits `artifact_name`/`id_rule`/`condition`; enabled by default in `example/obsidian-driver` | Handle both `'allowed'` and `'values'` (or fix `tasks.py`), use `.get()` defensively, assert `TASK.status.values == ['open', 'closed']` |
| E3 | Engineering | 💡 Recommendation | Back-Compat / Architecture | Adding read token `'location'` to `WRITE_CAPABILITIES` breaks exact-set tests and truthiness checks for writability | Call out explicitly as a breaking contract change in `CHANGELOG.md` or separate read/write capabilities |
| E4 | Engineering | 💡 Recommendation | Failure Modes / Edge Cases | `segment.rstrip('\n')` leaves `\r\n` intact on raw CRLF inputs, causing off-by-one `content_end` | Use `segment.rstrip('\r\n')` and add a CRLF test case |
| E5 | Engineering | 💡 Recommendation | Architecture | Untyped `dict \| None` `ArtifactView.location` diverges from `@dataclass` conventions in `api.py` | Consider a frozen `ArtifactLocation` dataclass or a `TypedDict` |
| E6 | Engineering | 💡 Recommendation | Failure Modes / Performance | `_to_view` resolves extractor class per artifact without guarding `artifact.record is None` | Guard `artifact.record` and cache `LOCATION_SUPPORT` per driver |
| E7 | Engineering | 💡 Recommendation | Operational Readiness | No-aliasing test should cover nested lists (`values`, `custom_values`) and `condition` dicts | Extend mutation test to nested containers inside `metamodel()` output |
| E8 | Engineering | 💡 Recommendation | Verification Note | `TextExtractor` `end_line` calculation verified inclusive at `text.py:153-157` | Keep as-is and cover with a multi-line `text`-driver test |

---

## Verdict

**PROCEED WITH UPDATES**

The architecture is sound and properly minimal, with no need to rethink the approach. Resolve **E1** (`location_builder` positional collision in `ipynb.py`) and **E2** (`IMPLICIT_TASK_METAMODEL` `'values'` vs `'allowed'` mismatch in `tasks.py`) in the spec before task splitting; incorporate the remaining recommendations as appropriate during the same update.

