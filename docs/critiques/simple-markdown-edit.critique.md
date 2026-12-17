---
status: applied
target: ../specs/simple-markdown-edit.md
target-revision: 081a1a8
---

# Critique: Simple Markdown Edit Parity and NBSP Warning

## Executive Summary

The specification [simple-markdown-edit.md](../specs/simple-markdown-edit.md) combines two coherent, well-motivated improvements from [simple-markdown-edit.md](../seed/simple-markdown-edit.md) and [nbsp-in-text-not-blocking-attr-ops.md](../seed/nbsp-in-text-not-blocking-attr-ops.md): unlocking CLI edit parity for the `simple-markdown` driver and splitting NBSP handling into attribute errors vs contents warnings.

However, grounding the specification against [simple_markdown.py](../../src/syntagmax/extractors/simple_markdown.py), [edit_attrs.py](../../src/syntagmax/edit_attrs.py), [edit.py](../../src/syntagmax/edit.py), [edit_markers.py](../../src/syntagmax/edit_markers.py), and [markdown.py](../../src/syntagmax/extractors/markdown.py) reveals **three Must-Address gaps**:

1. **Broken CRLF and UTF-8 BOM round-tripping in `SimpleMarkdownExtractor`**: The spec assumes extractor-level edit support is complete and needs only command-gate changes, tests, and docs, whereas existing `SimpleMarkdownExtractor` edit methods normalize `\r\n` to `\n` on read, dump YAML with `\n`, and fail to strip UTF-8 BOMs.
2. **Pre-parse vs post-parse NBSP detection in `simple-markdown` frontmatter**: Checking NBSP *after* `yaml.safe_load` causes YAML-syntax NBSPs (e.g. indentation or `key:\xa0val`) to fail as `Malformed YAML frontmatter` instead of the specified NBSP `ErrorBlock`, and the `{line}` / message contract for `simple-markdown` is underspecified.
3. **Missing `README.md` documentation scope**: [README.md](../../README.md) explicitly states that only the Obsidian driver is supported for `edit attrs`, yet Task Outline item 5 omits `README.md`.

**Verdict: ⚠️ PROCEED WITH UPDATES** — All Must-Address findings are resolvable without changing the overall architecture.

---

## Product Lens Findings

### 1a. Problem Validation
- **P2 (💡 Recommendation) — Two independent features bundled in one spec**:
  `simple-markdown` edit parity (Tasks 3–4) and NBSP error/warning splitting (Tasks 1–2) are orthogonal. While combining them was explicitly accepted via Q1 (`default-applied`), bundling increases review and rollback coupling if one stream encounters regressions.
  - **Suggestion**: Keep implementation and PR commits/tasks cleanly partitioned (Tasks 1–2 vs Tasks 3–4) so either stream can be reverted independently if needed.

### 1b. User Value Assessment & 1d. Edge Cases & User Experience
- **P1 (🎯 Must-Address) — `README.md` still claims Obsidian-only support**:
  [README.md](../../README.md) states under `edit attrs`: *"Only the Obsidian driver is supported."* Task Outline item 5 mentions only *"Documentation (reference for edit commands and drivers) and changelog"*, omitting `README.md` (and violating the project requirement to update both `README.md` and `docs/reference/`).
  - **Suggestion**: Expand Task Outline item 5 and Requirements/Testing to explicitly update `README.md` alongside `docs/reference/CLI.md` and `docs/reference/configuration.md`.

- **P3 (🤔 Question) — Filename-derived IDs during `edit identification` without `--force`**:
  Requirement 6 states: *"Files are never renamed; artifacts whose ID comes from the filename get an `id` key on renumbering."* In [edit.py](../../src/syntagmax/edit.py) (`renumber_artifacts`), a file named `REQ-001.md` with no `id` in frontmatter extracts with `aid = 'REQ-001'`, which already matches `{atype}-{num:3}`, so `needs_renumber` evaluates to `False` and no `id` key is written unless `--force` is used (or the filename does not match the schema, e.g. `my-feature.md`).
  - **Suggestion**: Clarify in Requirement 6 whether `id` is written only when `renumber_artifacts` actually assigns a new ID (non-matching filename or `--force`), or whether `edit identification` should always materialize missing `id` keys in `simple-markdown` frontmatter.

- **P4 (🤔 Question) — `edit markers` notice behaviour under `--all` vs `--section` and exit code**:
  Requirement 4 states that non-obsidian sections are *"reported as not applicable with a clear message instead of being silently skipped"*. Currently [edit_markers.py](../../src/syntagmax/edit_markers.py) skips non-obsidian records before checking `section` and prints `[red]Error: Section "..." not found or has no markers configured.[/red]` (exiting 0). It is unspecified whether `--all` should emit a notice for every non-obsidian section in mixed projects (which may be noisy for `ipynb`/`markdown`/`simple-markdown` sections) or only when `--section` explicitly targets a non-obsidian section, and whether the exit code should be 0 or non-zero.
  - **Suggestion**: Specify that `--section <non-obsidian>` emits the "not applicable" notice (and define the expected exit code), while `--all` either summarizes or skips non-obsidian sections without per-section noise.

### 1e. Success Measurement
- No blocking gaps; `pytest tests` and `ruff` checks provide objective verification, though `ruff` and `.mo` compilation should be noted (see E5).

---

## Engineering Lens Findings

### 2a. Architecture Soundness & 2b. Failure Mode Analysis
- **E1 (🎯 Must-Address) — `SimpleMarkdownExtractor` breaks Requirement 5 (CRLF) and UTF-8 BOM round-tripping**:
  The spec's Discovery note assumes *"the extractor-level edit support already exists, so the scope of the edit part is the command gate, tests and docs"*, so Task Outline has no extractor edit-fix task. Inspection of [simple_markdown.py](../../src/syntagmax/extractors/simple_markdown.py) shows three concrete bugs that violate Requirements 5 and 6:
  1. `update_artifacts` (line 119) and `update_artifact_attributes` (line 164) read files with `filepath.read_text(encoding='utf-8')`, which translates `\r\n` to `\n` before `_roundtrip_frontmatter` (line 69) checks `'\r\n' in text`.
  2. `_serialize_frontmatter` (lines 97–105) dumps `yaml_text` from `ruamel.yaml` with `\n` rather than `newline`, producing mixed line endings inside frontmatter; `update_artifacts` (line 143) also writes with `filepath.write_text(text, encoding='utf-8')` instead of `newline=''`.
  3. `extract_blocks_from_file` (line 210) reads with `encoding='utf-8-sig'`, whereas `update_artifacts` and `update_artifact_attributes` read with `encoding='utf-8'`. On a file with a UTF-8 BOM (`\ufeff`), `_FRONTMATTER_RE` (`^---`) fails to match, causing `_roundtrip_frontmatter` to treat the file as having no frontmatter and prepend a duplicate `---` block.
  - **Suggestion**: Add a task to Task Outline (and update Proposed Solution) to fix `SimpleMarkdownExtractor` so edit reads preserve raw line endings (e.g. `read_bytes().decode('utf-8-sig')` or `open(..., encoding='utf-8-sig', newline='')`, preserving BOM if needed or stripping consistently), normalize `yaml_text` line endings to `newline`, and write `update_artifacts` with `newline=''`.

- **E2 (🎯 Must-Address) — NBSP check ordering in `simple-markdown` frontmatter and `{line}` contract**:
  Proposed Solution states: *"Simple-markdown: after frontmatter parsing, NBSP in the frontmatter text → `ErrorBlock`; NBSP in the body → warning."*
  1. In PyYAML (`yaml.safe_load`), `\xa0` is not valid YAML whitespace. If an NBSP appears in YAML indentation or after a colon (e.g. `status:\xa0draft`), `yaml.safe_load` inside `_parse_frontmatter` raises `yaml.YAMLError` before any post-parse check executes, returning `"Malformed YAML frontmatter"` instead of the NBSP `ErrorBlock`.
  2. Proposed Solution gives only one message template: `Non-breaking space (NBSP) detected in contents of requirement at line {line} in {file}`. It does not specify how `{line}` is computed for `simple-markdown` (first NBSP line in the body/frontmatter vs `1`, or a line-less variant when unknown per Requirement 10), nor whether `simple-markdown` frontmatter NBSP errors reuse the `markdown.py` `"in requirement"` text.
  - **Suggestion**: Specify checking raw frontmatter text (`match.group(1)`) for `\xa0` *before* `yaml.safe_load` (while keeping malformed non-NBSP YAML as a parse error), and explicitly define `{line}` computation (e.g. `1 + raw_text[:idx].count('\n')`) and the exact error/warning message templates for `simple-markdown`.

- **E3 (💡 Recommendation) — Edge cases for no-frontmatter `del` and reserved keys (`id`, `atype`, `contents`)**:
  1. **No-frontmatter `del`**: `edit_attrs.py` skips `_artifact_has_attr` for `del` and `replace`. On a `simple-markdown` file with no frontmatter, `SimpleMarkdownExtractor.update_artifact_attributes` runs `_roundtrip_frontmatter` → `CommentedMap()` and `_serialize_frontmatter` writes an empty `---\n\n---` block into a plain Markdown file. Non-dict frontmatter is similarly overwritten.
  2. **Reserved keys and case-sensitivity**: `_artifact_has_attr` in [edit_attrs.py](../../src/syntagmax/edit_attrs.py) (line 302) excludes `'id'` and `'contents'`, and `SimpleMarkdownExtractor.extract_blocks_from_file` pops `'atype'` before populating `artifact.fields`. Meanwhile, `SimpleMarkdownExtractor.update_artifact_attributes` (`add`, line 172) checks `if attr_name not in data:` case-sensitively (unlike `del` and `replace`). Running `edit attrs -o add -n id` or `-n contents` or `-n AType` can overwrite or inject reserved keys.
  - **Suggestion**: Guard `del` on no-frontmatter files (skip writing when no frontmatter exists), make `add` in `update_artifact_attributes` case-insensitive, and clarify whether `edit attrs` forbids or allows mutating `id`/`atype`/`contents`.

- **E4 (💡 Recommendation) — `--warnings-as-errors` write-before-fail behaviour**:
  In [cli.py](../../src/syntagmax/cli.py), `WarningsAsErrorsHandler` raises `FatalError` in `process_result` *after* the command completes. Consequently, `edit attrs` or `edit identification` on an artifact with contents-only NBSP under `--warnings-as-errors` will write the modified files to disk and then exit non-zero.
  - **Suggestion**: Confirm in the spec whether post-command escalation (files written, exit non-zero) is intended, or if `edit` commands should abort before writing when `warnings_as_errors` is active.

### 2e. Testing Strategy & 2f. Operational Readiness
- **E5 (💡 Recommendation) — Missing `ruff` check and `.mo` catalog compilation**:
  Testing & Risk Strategy specifies `pytest tests`, which is good, but omits `ruff` verification (required by project standards) and compiling `.mo` binary catalogs (`en` and `ru`) after updating `.po` files for the new NBSP warning string.
  - **Suggestion**: Add `ruff` (no errors or warnings) and `.mo` catalog compilation/verification to Testing & Risk Strategy.

---

## Cross-Lens Insights

- **X1 (🎯 Must-Address) — Discovery Assumption vs Line-Ending/BOM Reality (`Scope × Risk`)**:
  Product Requirement 5 promises CRLF and formatting preservation, and Testing & Risk Strategy explicitly lists CRLF tests, yet the spec's Discovery note assumed `SimpleMarkdownExtractor` already worked and omitted extractor edit fixes from Task Outline. Fixing `SimpleMarkdownExtractor` (E1) aligns the implementation plan with the promised user behaviour.
- **X2 (💡 Recommendation) — `README.md` Parity (`Discoverability × Documentation`)**:
  Users checking `README.md` will still be told `edit attrs` is Obsidian-only unless Task 5 explicitly includes `README.md` alongside `docs/reference/`.

---

## Findings Summary Table

| ID | Lens | Severity | Category | Finding | Suggestion |
|----|------|----------|----------|---------|------------|
| P1 | Product | 🎯 | Documentation / UX | `README.md` explicitly states `edit attrs` is Obsidian-only, and Task 5 omits `README.md` | Include `README.md` in Task 5 alongside `docs/reference/` and changelog |
| E1 | Engineering | 🎯 | Failure Modes / Architecture | `SimpleMarkdownExtractor` normalizes CRLF to LF on read, dumps YAML with `\n`, and fails on UTF-8 BOMs during edits, violating Req 5 | Add a task to fix `read`/`write` newline handling, YAML `\r\n` serialization, and `utf-8-sig` BOM handling in `SimpleMarkdownExtractor` |
| E2 | Engineering | 🎯 | Failure Modes / Contract | Checking NBSP *after* `yaml.safe_load` causes YAML-syntax NBSPs to fail as malformed YAML; `{line}` and message wording for `simple-markdown` are unspecified | Check raw frontmatter text for `\xa0` before `yaml.safe_load`; define exact `{line}` calculation and message templates |
| P2 | Product | 💡 | Problem Validation | Two independent features (edit parity and NBSP split) are bundled in one spec | Keep tasks/commits cleanly separated (`Tasks 1–2` vs `Tasks 3–4`) for independent rollback |
| P3 | Product | 🤔 | Edge Cases & UX | Req 6 says filename-derived IDs get an `id` key on renumbering, but `edit.py` keeps schema-matching filename IDs unchanged unless `--force` is passed | Clarify whether `id` is written only when renumbered/forced or always materialized |
| P4 | Product | 🤔 | Edge Cases & UX | `edit markers` notice behaviour on `--all` vs `--section` and exit code on non-obsidian sections are unspecified | Define `--section` vs `--all` notice behaviour and exit code |
| E3 | Engineering | 💡 | Failure Modes / Edge Cases | `del` on no-frontmatter files injects empty `---\n\n---`; `add` in `update_artifact_attributes` is case-sensitive; reserved keys (`id`, `atype`, `contents`) are unguarded | Skip no-op `del` without frontmatter, make `add` case-insensitive, and clarify reserved-key handling |
| E4 | Engineering | 💡 | Failure Modes | `--warnings-as-errors` escalates in `process_result` *after* `edit` commands have already written files | Clarify whether write-then-fail is acceptable or if `edit` should abort before writing |
| E5 | Engineering | 💡 | Testing Strategy | Testing & Risk Strategy omits `ruff` and `.mo` catalog compilation | Add `ruff` check and `.mo` compilation verification to Testing & Risk Strategy |
