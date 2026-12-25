---
generated-by: "Plan Spec"
spec: docs/specs/metamodel-and-artifact-location.md
generated-at: 2026-12-25T10:59:00+02:00
status: resolved
round: 1
---

# Plan Questionnaire: Machine-readable metamodel and artifact location in `syntagmax.api`

- **Seed(s)**: `docs/seed/metamodel-and-artifact-location.md`
- **Refining notes**: None (Autoflow, non-interactive: every question is `default-applied`)

## Round 1 — 2026-12-25

### Q1: Which parts of the seed's metamodel sketch have no source in the DSL?
- **Why it matters**: The seed shows `name` (display name), `range` constraints, and a single `parent` with relation `reference`. The in-memory metamodel is a plain dict with none of these.
- **Recommended default**: Do not invent data. Omit `name` (the DSL has no display name; `atype` is the identifier). Emit no range output (the DSL has only `string`, `integer`, `date`, `boolean`, `reference`, `enum`); document that range is reserved for a future DSL change. Express parentage as a `parents` list.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q1 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q1 -->

### Q2: How is parentage represented?
- **Why it matters**: Parentage lives in `trace from X to A or B` rules (multiple targets) and in `reference to parent` attributes (no target type).
- **Recommended default**: Each artifact type has `parents`: a list of `{atype, relation: "trace", mandatory, mode, condition}` derived from trace rules where the type is the source. Attributes of type `reference` carry `to_parent: true|false`. No `relation: "reference"` entries are emitted because such attributes name no parent type.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q2 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q2 -->

### Q3: How are conditional and repeated attribute rules represented?
- **Why it matters**: An attribute may be declared several times with different `if [not] anchor` conditions; the metamodel stores a list of rules per attribute.
- **Recommended default**: One entry per attribute name, in first-declaration order. Flat summary fields (`type`, `mandatory`, `multiple`, `values`, ...) follow `is_attribute_mandatory` semantics (mandatory if any rule is mandatory; conditions are not evaluated). When any rule has a condition or several rules exist with differing definitions, a `rules` array lists every rule in declaration order, each with its own `type`, `mandatory`, `multiple`, `values` and `condition` (`{anchor, negated}` or `null`).
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q3 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q3 -->

### Q4: Where does `marker` come from, and what if there is none?
- **Why it matters**: Marker is an `InputRecord` property, not a metamodel property. Several records may share an atype.
- **Recommended default**: `marker` is the marker of the first configured input record with `driver == 'obsidian'` and `default_atype == atype`; otherwise `null`. The key is always present.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q4 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q4 -->

### Q5: No metamodel configured, and implicit TASK types?
- **Why it matters**: `Config.metamodel` is `None` when no metamodel file is configured; `inject_task_metamodel` adds TASK types when tasks are enabled.
- **Recommended default**: With no metamodel, return `{"schema_version": 1, "artifact_types": []}`. Whatever `Config.metamodel` contains (including injected TASK types) is serialized; the API does not filter.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q5 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q5 -->

### Q6: Shape of `location` and the `ArtifactView` change
- **Why it matters**: Public contract; the seed text mentions columns, the example does not.
- **Recommended default**: `ArtifactView.location: dict[str, object] | None = None` (after `body`, defaulted) with exactly `{"file": str, "start_line": int, "end_line": int}`; `file` is the base-dir-relative POSIX path from the artifact's location. No columns (no driver computes them). One mapping in `_to_view` serves `get`, `query` and `search`.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q6 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q6 -->

### Q7: Which drivers report a location?
- **Why it matters**: Obsidian and text produce true file line ranges; ipynb lines are cell-relative; simple-markdown and sidecar are whole-file/binary.
- **Recommended default**: `obsidian` and `text` report a location. `ipynb`, `simple-markdown`, `sidecar` (and any plugin driver that does not opt in) report `null`. Whole-file artifacts are not reported as a line range.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q7 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q7 -->

### Q8: What does `end_line` mean, given the extractor's current behavior?
- **Why it matters**: A probe of the obsidian driver shows `end_line` is the last line for YAML-, `[/TAG]`- and EOF-terminated artifacts, but one line past the artifact for blank-line-terminated (reported 8, artifact ends on 7) and heading-terminated (reported 21, artifact ends on 20) artifacts. A client replacing `[start_line, end_line]` would delete a following line. The write path relies on the current `loc_lines` values.
- **Recommended default**: The API contract is **inclusive last line that belongs to the artifact**. Do not change `LineLocation.loc_lines` (diagnostics and the write seam depend on it). Instead, the markdown extractor records an additional optional inclusive end (`LineLocation.content_end`, default `None` meaning `loc_lines[1]`), computed from the segment text with trailing blank lines excluded and without the terminating heading/marker line. `_to_view` uses `content_end` when present.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q8 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q8 -->

### Q9: How does `capabilities` report location support?
- **Why it matters**: The seed says `capabilities` reports it. Existing tests assert exact sets (`{'edit','create','delete'}`, `set()`), and the doc presents the set as write capabilities.
- **Recommended default**: Add a class attribute `Extractor.LOCATION_SUPPORT: bool = False` (True for obsidian and text) and include the token `'location'` in `Session.capabilities()` for such drivers. Update the two existing tests and the documented table. Hosts that test membership (`'edit' in caps`) are unaffected.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q9 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q9 -->

### Q10: Where does the metamodel serializer live, and is the output schema-validated?
- **Why it matters**: Placement and testability.
- **Recommended default**: A pure function `metamodel_to_dict(metamodel, input_records)` in `src/syntagmax/metamodel.py`, called by `Session.metamodel()`. No JSON Schema file is added; the shape is documented in `docs/reference/embedding-api.md` and enforced by tests. `Session.metamodel()` takes no lock and returns a fresh dict on each call, so hosts cannot corrupt shared state.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q10 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q10 -->

## Assumptions (applied if questions are left at their defaults)

- Q1: no `name`, no range output.
- Q2: `parents` list from trace rules; `to_parent` flag on reference attributes.
- Q3: flat summary plus `rules` for conditional/repeated rules.
- Q4: `marker` from the first obsidian record for the atype, else `null`.
- Q5: empty `artifact_types` when no metamodel; TASK types passed through.
- Q6: `{file, start_line, end_line}`, no columns.
- Q7: obsidian and text only.
- Q8: inclusive end via new optional `content_end`; `loc_lines` unchanged.
- Q9: `'location'` token in `capabilities()`.
- Q10: serializer in `metamodel.py`; no JSON Schema file.
