---
generated-by: "Plan Spec"
source: docs/seed/metamodel-and-artifact-location.md
generated-at: 2026-12-25T11:05:00+02:00
status: implemented
critiqued-revision: 599d6a9
---

# Spec: Machine-readable metamodel and artifact location in `syntagmax.api`

## Problem Statement

External clients (an Obsidian forms plugin, reqviewer) need two things from `syntagmax.api` that are not public today:

1. The project metamodel as a JSON-serializable dictionary, so they do not parse `project.syntagmax` or read `config.toml`.
2. Each artifact's location in its source (file and line range), so an editor can replace an artifact block with a widget without guessing boundaries.

## Requirements

Acceptance criteria are user-observable. Numbering follows the seed's criteria where applicable.

**Metamodel**

- R1. `Session.metamodel()` returns a `dict` that passes `json.dumps` unchanged, for every example project and for a project with no metamodel.
- R2. The result has `schema_version: 1` and `artifact_types`, a list in `project.syntagmax` declaration order.
- R3. Each artifact type has `atype`, `marker` (`str` or `null`, key always present), `attributes`, and `parents`.
- R4. `attributes` lists one entry per declared attribute name in first-declaration order, including `id` and `contents`, each flagged `builtin: true`; other attributes carry `builtin: false`.
- R5. Each attribute has `name`, `type` (`string`, `integer`, `date`, `boolean`, `reference`, `enum`), `mandatory`, `multiple`, `builtin`; plus `values` for `enum`; `custom_values` (`{true: [...], false: [...]}`) for boolean attributes that declare them; `to_parent` for `reference`; `schema` for an `id` rule that declares an ID schema.
- R6. `mandatory` is true when any rule for the attribute is mandatory (conditions not evaluated), matching `is_attribute_mandatory`.
- R7. When an attribute has any conditional rule or several rules, the entry also has `rules`: every rule in declaration order, each with `type`, `mandatory`, `multiple`, the same type-specific keys, and `condition` (`{anchor, negated}` or `null`).
- R8. `parents` lists one `{atype, relation: "trace", mandatory, mode, condition}` entry per target of each `trace from <this type> to ...` rule, in declaration order.
- R9. With no metamodel configured, the result is `{"schema_version": 1, "artifact_types": []}`.
- R10. The call is read-only, takes no lock, does not load artifacts, and returns a fresh dict (mutating it does not affect later calls or the session).
- R11. No range constraints are emitted (the DSL has none); no display `name` is emitted.

**Location**

- R12. `ArtifactView` gains `location: dict | None = None` with exactly `{"file", "start_line", "end_line"}` (1-based, inclusive) when known. `file` is the base-dir-relative POSIX path. `get`, `query` and `search` all populate it.
- R13. `end_line` is the last line that belongs to the artifact. For a file with several artifacts, each artifact gets its own correct range, for every terminator kind: YAML block, `[/TAG]`, blank line, heading or next marker, and end of file (with and without a trailing newline).
- R14. Drivers `obsidian` and `text` report a location. `ipynb`, `simple-markdown`, `sidecar` and drivers that do not opt in return `location = None`.
- R15. `Session.capabilities()` includes the token `'location'` exactly for drivers that report a location. Write capabilities are unchanged.
- R16. Existing behavior is unchanged: diagnostics locations, the write seam (`edit`, `create`, `delete`) and existing `ArtifactView` construction without `location` keep working.

**Docs and tests**

- R17. `docs/reference/embedding-api.md` documents `metamodel()`, its schema, `ArtifactView.location`, the end-line semantics, and the `'location'` capability. `CHANGELOG.md` has an entry under `[Unreleased]` / `Added`.
- R18. Tests cover both features (see Testing & Risk Strategy).

Out of scope: writing the metamodel through the API, changing the `project.syntagmax` format or grammar, columns, range constraints, location support for drivers other than obsidian and text.

## Background

- `syntagmax.api` is the single module `src/syntagmax/api.py`. `Session._to_view` (one place) builds every `ArtifactView` for `get`, `query` and `search`. `ArtifactView` already added an optional defaulted field (`body`) for backward compatibility; `location` follows that pattern.
- `Session.capabilities()` returns `set(extractor_cls.WRITE_CAPABILITIES)`. `Extractor.WRITE_CAPABILITIES` is a class attribute (`extractors/extractor.py`); obsidian sets `{'edit','create','delete'}`. `tests/test_api.py::test_capabilities_obsidian_and_non_obsidian` asserts exact sets.
- The metamodel is a plain nested dict from `metamodel.load_metamodel`: `{'artifacts': {atype: {'artifact_name', 'attributes': {name: [rule, ...]}}}, 'traces': {source: [trace_rule, ...]}}`. Attribute dict insertion order equals declaration order. A rule is `{name, presence, multiple, type_info, condition, id_rule[, schema]}`. `type_info` is one of `{'type': 'string'|'integer'|'date'}`, `{'type': 'boolean'[, 'custom_values': {'true': [...], 'false': [...]}]}`, `{'type': 'reference', 'to_parent': bool}`, `{'type': 'enum', 'allowed': [...]}`. A trace rule is `{source, targets, presence, mode, condition}`.
- `Config.metamodel` is `None` when no metamodel file is configured; `inject_task_metamodel` adds TASK types when tasks are enabled.
- `marker` is an `InputRecord` property (`marker or atype`), not part of the metamodel; several records can share an `atype`.
- `Artifact.location` is a `Location`: `FileLocation` (sidecar, simple-markdown), `LineLocation(loc_file, loc_lines)` (markdown/obsidian, text), `NotebookLocation(LineLocation)` (ipynb; lines are relative to the cell). `loc_file` is relative to the base dir in POSIX form.
- Markdown line numbers are computed in `MarkdownExtractor._extract_blocks_from_markdown`: `end_line = markdown.count('\n', 0, segment_end) + 1`. A probe of the obsidian driver on a multi-artifact file showed `loc_lines` end is the last line for YAML-, `[/TAG]`- and EOF-without-newline-terminated artifacts, but one past the artifact for blank-line-terminated (reported 8, last line 7) and heading-terminated (reported 21, last line 20) artifacts. The write path (`lines[start-1:end]`) and diagnostics depend on current `loc_lines`.
- Tests: `tests/test_api.py` (helpers `_facade_session`, `_copy_example_project`; example at `example/obsidian-driver`), `tests/test_extractors.py`, `tests/test_marked_fragments.py`. Conventions: ruff (line length 160, single quotes), `pytest tests`, SPDX/author header, no version bump for features.

## Proposed Solution

```mermaid
flowchart LR
    DSL[project.syntagmax] --> LM[load_metamodel] --> CFG[Config.metamodel dict]
    CFG --> SER[metamodel_to_dict]
    REC[Config.input_records] --> SER
    SER --> SM[Session.metamodel]
    MD[MarkdownExtractor] -->|LineLocation + content_end| ART[Artifact.location]
    TX[TextExtractor] -->|LineLocation| ART
    ART --> TV[Session._to_view] --> AV[ArtifactView.location]
    EXT[Extractor.LOCATION_SUPPORT] --> CAP[Session.capabilities]
```

### Metamodel serialization

A pure function `metamodel_to_dict(metamodel: dict | None, input_records: Iterable[InputRecord]) -> dict` in `src/syntagmax/metamodel.py`. It builds new containers (never aliases the source dict). `Session.metamodel()` calls it with `self._config.metamodel` and `self._config.input_records()`.

Example output (abridged, shape normative):

```json
{
  "schema_version": 1,
  "artifact_types": [
    {
      "atype": "REQ",
      "marker": "REQ",
      "attributes": [
        {"name": "id", "type": "string", "mandatory": true, "multiple": false, "builtin": true, "schema": "REQ-{num:3}"},
        {"name": "status", "type": "enum", "values": ["draft", "approved"], "mandatory": false, "multiple": false, "builtin": false},
        {"name": "contents", "type": "string", "mandatory": true, "multiple": false, "builtin": true}
      ],
      "parents": [
        {"atype": "SYS", "relation": "trace", "mandatory": true, "mode": "timestamp", "condition": null}
      ]
    }
  ]
}
```

Tolerance of injected types: `inject_task_metamodel` (`src/syntagmax/tasks.py`) inserts `IMPLICIT_TASK_METAMODEL`, which has no `artifact_name`, `id_rule` or `condition` keys, uses `'values'` (not `'allowed'`) for enum options, and is the same dict object for every task atype. The serializer therefore reads enum options as `type_info.get('allowed', type_info.get('values', []))`, uses `.get()` for every optional rule key, takes the type name from the dict key (not `artifact_name`), and never mutates or aliases the source. `tasks.py` is not changed. The `example/obsidian-driver` config sets `tasks_enabled = true`, so `TASK` is present in that fixture.

Rules: flat summary fields come from the first rule's `type_info` (summary `mandatory`/`multiple` use "any rule"); `rules` is emitted per R7. `marker` is the marker of the first `obsidian` input record whose `default_atype` equals the type, else `null`. Absent optional keys (`values`, `custom_values`, `to_parent`, `schema`) are omitted, not `null`. Adding keys later is backward-compatible; renaming or removing a key requires bumping `schema_version`.

### Location

- `LineLocation` gains an optional attribute `content_end: int | None = None` (constructor keyword, default `None`). `loc_lines` is untouched.
- `MarkdownExtractor` sets `content_end` to the inclusive last line of the artifact: segment text with trailing newlines stripped, `content_end = start_line + segment.rstrip('\r\n').count('\n')`. The segment passed to `_process_segment` already excludes the terminating heading/marker line. The `location_builder` callback signature is **not** changed (`ipynb.py` already uses a third parameter, `ci=cell_idx`, for the cell index). Instead `_process_segment` receives `content_end` and, after the artifact is built, sets `artifact.location.content_end` only when `type(artifact.location) is LineLocation` (exact type, so `NotebookLocation` is never touched and is reported as `None`). Segments are stripped with `rstrip('\r\n')` so CRLF input is handled.
- `TextExtractor`'s `end_line` is already inclusive (line of the end token) and needs no change.
- `Extractor.LOCATION_SUPPORT: bool = False`; `ObsidianExtractor` and `TextExtractor` set `True`.
- `Session._to_view` maps `artifact.location`: `NotebookLocation` or non-`LineLocation` → `None`; otherwise a dict with `end_line = content_end if not None else loc_lines[1]`. A driver is also treated as location-less if its extractor class has `LOCATION_SUPPORT` false, so plugin drivers cannot leak unreliable ranges.
- `Session.capabilities()` returns `WRITE_CAPABILITIES | {'location'}` when `LOCATION_SUPPORT` is true.

## Testing & Risk Strategy

Critical paths and test levels:

- **Serializer unit tests** (`tests/test_metamodel_export.py`): small DSL fixtures covering each type (`string`, `integer`, `date`, `boolean` with and without custom values, `reference` with and without `to parent`, `enum`, `multiple`), `id ... as <schema>`, mandatory vs optional, conditional and repeated rules (R7), trace parents with several targets (R8), declaration-order preservation (R2, R4), `json.dumps` round-trip, no aliasing (mutate result, re-call), and `None` metamodel (R9).
- **API acceptance** (`tests/test_api.py`): on `example/obsidian-driver`, `Session.metamodel()` contains every declared type and attribute, and values match `project.syntagmax` (acceptance criteria 1 and 2). The injected `TASK` type (present in the example because `tasks_enabled = true`) is serialized without error and `TASK.status` has `values == ['open', 'closed']`. A no-aliasing test mutates nested lists (`values`, `custom_values`) and `condition` dicts in the result and re-calls. `marker` for `REQ`/`SYS` is correct and `null` for types without an obsidian record.
- **Location**: a `tmp_path` project with one file holding artifacts terminated by each kind (YAML, `[/TAG]`, blank line, heading, next marker, EOF with and without trailing newline, and CRLF line endings), plus an ipynb regression asserting `loc_cell` is unchanged. Assert `get` returns the exact inclusive range for each (acceptance criterion 3), and that `query` and `search` return the same `location` for the same artifact. Text driver (`src/` in the example) returns a range. Sidecar, simple-markdown and ipynb artifacts return `None` (criterion 4). `capabilities` includes `'location'` for obsidian and text only; the two existing capability tests are updated.
- **Regression**: existing extractor, write seam (`edit`/`delete` on multi-artifact files) and diagnostics-location tests pass unchanged, proving `loc_lines` semantics are intact. Add one write-seam regression on a blank-line-terminated artifact.
- **Docs**: a test or doc-check is not required; the doc update is reviewed in code review.

Risks and mitigations:

- *Off-by-one drift between `loc_lines` and `content_end`*: mitigated by the per-terminator test matrix and by leaving `loc_lines` untouched.
- *Hosts comparing the capabilities set by equality*: documented as a visible contract change; membership checks are unaffected.
- *Large projects*: `metamodel()` is O(declared attributes), never triggers extraction. `location` adds O(1) per view.
- *Information exposure*: output contains only schema-level data and project-relative paths; no absolute paths, no environment data.
- *Plugin drivers*: default `LOCATION_SUPPORT = False` keeps unknown drivers at `None`.

## Task Outline

1. **Metamodel serializer.** Implement `metamodel_to_dict` and its unit tests. Depends on: none.
2. **`Session.metamodel()`.** Wire it into the facade, handle `None`, add API acceptance tests. Depends on: 1.
3. **Inclusive end line in the markdown extractor.** Add `LineLocation.content_end`, compute it, add extractor-level tests for each terminator, add the write-seam regression. Depends on: none.
4. **Location in views and capabilities.** Add `Extractor.LOCATION_SUPPORT`, `ArtifactView.location`, `_to_view` mapping, the `'location'` capability, and API tests (including the non-supporting drivers). Depends on: 3.
5. **Docs.** Update `docs/reference/embedding-api.md` and `CHANGELOG.md`; run `ruff` and `pytest tests`. Depends on: 2, 4.

Tasks 1-2 and 3-4 are independent chains.

## Resolved Decisions

| Id | Decision | Source |
|----|----------|--------|
| D1 | No `name`, no range output; parentage as `parents` list | Q1 `default-applied` |
| D2 | `parents` from trace rules; `to_parent` flag on reference attributes | Q2 `default-applied` |
| D3 | Flat summary plus `rules` for conditional or repeated rules | Q3 `default-applied` |
| D4 | `marker` from first obsidian record for the atype, else `null` | Q4 `default-applied` |
| D5 | Empty `artifact_types` when no metamodel; TASK types passed through | Q5 `default-applied` |
| D6 | `location` is `{file, start_line, end_line}`; no columns | Q6 `default-applied` |
| D7 | Obsidian and text report a location; others `None` | Q7 `default-applied` |
| D8 | Inclusive end via new optional `content_end`; `loc_lines` unchanged | Q8 `default-applied` |
| D9 | `'location'` token in `capabilities()` via `LOCATION_SUPPORT` | Q9 `default-applied` |
| D10 | Serializer in `metamodel.py`; no JSON Schema file | Q10 `default-applied` |

Seed items dropped or narrowed, with reasons: `name` (no source in DSL), range constraints (not in DSL), `reference` relation kind (attributes name no parent type), columns (not computed by any driver), `parent` as a single object (a type can have several trace targets).
