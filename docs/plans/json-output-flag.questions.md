---
generated-by: "Plan Spec"
spec: docs/specs/json-output-flag.md
generated-at: 2026-11-28T13:10:00Z
status: resolved
round: 1
---

# Plan Questionnaire: Global `--json` Output Flag

- **Seed(s)**: `docs/seed/json-output-flag.md`
- **Refining notes**: None

Grounding: global options live on the `rms` group in `cli.py` and are stored in `Params`. Markdown outputs today come from:
- `analyze`: `Report.render()` (`report.py`), written to `<output_path>/report.md` or the console.
- `change`: `render_change_report` / `render_summary_report` (`change_render.py`), one file per record or a consolidated file.
- `publish`: `render_block_tree` (`publish.py`), producing a document with images.
- `trace`: matrix output; CSV rendering exists in `trace.py`.
- `ai`, `edit`, `ci`, `mcp`, `schema`, `init`: no Markdown report.

Answers already given: all commands that generate Markdown honor `--json`; schemas are my choice and must be documented.

## Round 1 — 2026-11-28

### Q1: Is `publish` in scope?
- **Why it matters**: `publish` creates a human-readable document (headings, tables, images) for DOCX/PDF conversion. A JSON form is a different thing from a report, and `--json` would break the downstream pandoc step.
- **Recommended default**: Include `analyze`, `change` (including `--summary` and `--single`), and `trace`. Exclude `publish` and fail with a clear error if `--json` is used with it. Say if you want `publish` JSON (a structured block tree) instead.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q1 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q1 -->

### Q2: Output file naming and location
- **Why it matters**: Reports default to `.md` file names such as `report.md`.
- **Recommended default**: Same directory and base name with a `.json` extension (e.g. `report.json`). An explicit `--output` path is used as given. `--output console` prints JSON to stdout.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q2 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q2 -->

### Q3: Stdout purity
- **Why it matters**: Machine consumers need stdout to contain only JSON. Today the tool prints status lines (via `rich`) and logs.
- **Recommended default**: With `--json`, human-readable status/progress messages go to stderr. Stdout carries only JSON when output is `console`.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q3 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q3 -->

### Q4: Schema design principles
- **Why it matters**: Fixes the contract for consumers.
- **Recommended default**: Each report is an object with `schema_version` (integer, starting at 1), `command`, and the data fields mirroring the Markdown sections (errors, metrics, changes, trace matrix). Keys are lowercase snake_case and not localized. Field values like error text follow the `--lang` setting.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q4 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q4 -->

### Q5: Schema documentation
- **Why it matters**: You asked for documented schemas.
- **Recommended default**: Ship JSON Schema files for each report in the package and document them in `docs/reference/` (the project never archives reference docs) with an example for each. A test validates real output against them.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q5 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q5 -->

### Q6: Rendering architecture
- **Why it matters**: Some renderers build Markdown directly from data; others may mix data collection and formatting.
- **Recommended default**: Where a data object already exists (`Report`, the change report data, the trace matrix), add a `to_dict()` / JSON serializer next to the Markdown renderer and leave the Markdown path untouched. Do not convert Markdown into JSON.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q6 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q6 -->

### Q7: Large content in JSON (change reports)
- **Why it matters**: Change reports include requirement text and diffs, and may include images.
- **Recommended default**: Include text and structured before/after values; images are referenced by path, not embedded. `--summary` omits content, as in Markdown.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q7 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q7 -->

### Q8: Config key
- **Why it matters**: Other global options (`log_level`, `warnings_as_errors`) have config-file equivalents.
- **Recommended default**: CLI flag only; no config key.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q8 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q8 -->

### Q9: Delivery order
- **Why it matters**: This is the largest of the five features.
- **Recommended default**: One spec; tasks ordered as: flag and plumbing, `analyze`, `change`, `trace`, then docs and schemas.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q9 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q9 -->

## Assumptions (applied if questions are left at their defaults)
- Q1: `analyze`, `change`, `trace` supported; `publish` rejects `--json`.
- Q2: `.json` files next to the Markdown defaults; `console` prints JSON.
- Q3: status messages go to stderr in JSON mode.
- Q4: versioned, snake_case, non-localized keys.
- Q5: JSON Schema files plus reference docs and tests.
- Q6: serializers added beside existing renderers.
- Q7: images referenced by path; `--summary` omits content.
- Q8: no config key.
- Q9: one spec, staged tasks.
