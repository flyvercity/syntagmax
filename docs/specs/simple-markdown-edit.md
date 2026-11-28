---
generated-by: "Plan Spec"
source: docs/seed/simple-markdown-edit.md
generated-at: 2026-11-28T13:30:00Z
status: implemented
critiqued-revision: d675c03
---

# Spec: Simple Markdown Edit Parity and NBSP Warning

Additional seed: `docs/seed/nbsp-in-text-not-blocking-attr-ops.md`.

## Problem Statement
1. The `simple-markdown` extractor already implements `update_artifacts` (ID) and `update_artifact_attributes` (YAML frontmatter), but the edit commands reject it: `edit attrs` raises "Only the obsidian driver is supported", and `edit markers` skips non-obsidian records.
2. Any NBSP anywhere in a markdown-driver requirement segment becomes an `ErrorBlock`, dropping the artifact and blocking attribute operations, even when the NBSP is only in free text.

## Requirements
### Simple-markdown editing
1. `edit attrs` (add/del/replace, `--csv` mapping, `--dry-run`) works on sections using the `simple-markdown` driver with `--type attr` (the default).
2. `edit attrs --type field` on a simple-markdown section fails with a clear message (inline fields do not exist in this driver).
3. `edit identification` already updates `id` in the frontmatter for simple-markdown; this stays working and is covered by tests through the CLI.
4. `edit markers` remains obsidian-only; a section using another driver is reported as not applicable with a clear message instead of being silently skipped.
5. Edits preserve key order, comments, quotes, the body (ruamel round-trip), CRLF/LF line endings (including inside the rewritten frontmatter) and a leading UTF-8 BOM. The extractor's edit methods must read and write without newline translation and handle the BOM like `extract_blocks_from_file` does.
6. Files are never renamed; artifacts whose ID comes from the filename get an `id` key on renumbering.
7. Dry-run reports planned changes and writes nothing.

### NBSP handling (Obsidian/markdown and simple-markdown)
8. NBSP in an artifact's attributes (YAML attrs; for simple-markdown, the frontmatter) remains an error and the artifact is not extracted.
9. NBSP only in an artifact's contents is a warning (all commands), the artifact is extracted, and attribute operations on it succeed. `--warnings-as-errors` still escalates it.
10. The warning is localized (en and ru) and names the line (where known) and the file.
11. For simple-markdown, an NBSP in the raw frontmatter text is reported as the NBSP `ErrorBlock` even when it breaks YAML syntax (for example `key:\xa0value` or in indentation); it is checked on the raw frontmatter text before YAML parsing. Other malformed YAML still yields the existing malformed-frontmatter error.

## Background
- `edit_attrs.py::manipulate_attributes` rejects `driver != 'obsidian'` and calls `extractor.update_artifact_attributes(loc_file, updates, target_type)`. `_artifact_has_attr` has an Obsidian-specific branch (`MarkdownArtifact`) and a generic fields fallback, which is what simple-markdown will use.
- `SimpleMarkdownExtractor` (`extractors/simple_markdown.py`) round-trips frontmatter with ruamel and raises `NotImplementedError` for `target_type != 'attr'`.
- `edit.py::renumber_artifacts` calls `update_artifacts` on any extractor that has it.
- `extractors/markdown.py::_process_segment` checks `'\xa0' in segment` after parsing and returns `ErrorBlock`.
- `SimpleMarkdownExtractor.extract_blocks_from_file` has no NBSP check.
- Existing tests: `tests/test_simple_markdown_editing.py` (extractor-level), `tests/test_edit_attrs.py`.

## Proposed Solution
### Edit gate
Replace the obsidian-only check in `manipulate_attributes` with a capability check: drivers `obsidian` and `simple-markdown` are supported. For simple-markdown reject `target_type == 'field'` up front with a clear `FatalError`. `edit markers` emits an explicit "not applicable" notice for non-obsidian sections.

### Extractor edit fixes (simple-markdown)
`update_artifacts` and `update_artifact_attributes` read with `read_text(encoding='utf-8')` (translating CRLF to LF and failing on a BOM) and `update_artifacts` writes without `newline=''`. Fix: read via bytes decoded as `utf-8-sig` without newline translation, detect the newline from the raw text, normalise ruamel output to that newline, write with `newline=''`, and preserve the BOM on write when present. This is in scope because requirement 5 depends on it.

### NBSP split
Obsidian/markdown: after parsing, test NBSP separately on the YAML text and the inline field text/markers area (error) versus the contents text (warning). Contents-only NBSP → `lg.warning(...)` and continue building the artifact. Fields written inline count as attributes (error).

Simple-markdown: NBSP in the raw frontmatter text (checked before `yaml.safe_load`) → `ErrorBlock`; NBSP in the body → warning. `{line}` is `1 + text[:index_of_first_nbsp].count('\n')` within the whole file (line 1 is the opening `---`). The error message reuses the existing attribute-NBSP wording (`... in attributes of requirement at line {line} in {file}`).

```mermaid
flowchart TD
    S[segment / file] --> A{NBSP in attributes?}
    A -- yes --> E[ErrorBlock, artifact dropped]
    A -- no --> C{NBSP in contents?}
    C -- yes --> W[warning, artifact kept]
    C -- no --> K[artifact kept]
    W --> K
```

Message: `Non-breaking space (NBSP) detected in contents of requirement at line {line} in {file}` (en) with a Russian translation in the catalog; the existing attribute error message keeps its text.

## Testing & Risk Strategy
- CLI tests for `edit attrs` add/del/replace/csv/dry-run on a simple-markdown section; `--type field` error; non-supported driver message unchanged for other drivers (`markdown`, `ipynb`).
- `edit identification` on simple-markdown through the CLI, including filename-derived IDs (an `id` key is inserted, the file is not renamed).
- Formatting preservation: comments, quote style, key order, CRLF, body untouched.
- NBSP matrix for both drivers: attrs only, contents only, both, neither; extraction result, severity, and `--warnings-as-errors` escalation; attribute operation succeeds on contents-only NBSP artifact.
- Localization: Russian warning under `--lang ru`.
- Risk: mis-attributing NBSP location in Obsidian segments (inline field text vs contents). Mitigation: derive location from parsed tree parts (`req.yaml`, `req.fields`, `req.contents`), and test on realistic samples.
- Risk: warning noise for existing users who had NBSP errors. Accepted by design.
- CRLF and BOM edit round-trip tests at the extractor level (the main risk for requirement 5).
- NBSP in YAML syntax position (`key:\xa0value`) on simple-markdown yields the NBSP error, not the malformed-YAML error.
- Run `pytest tests`; no errors or warnings.

## Task Outline
1. NBSP split in the markdown (Obsidian) extractor, with localized warning.
2. NBSP checks in the simple-markdown extractor (pre-parse frontmatter check, line computation).
3. Fix CRLF/BOM handling in the `SimpleMarkdownExtractor` edit methods, then enable simple-markdown in `edit attrs`, with `field` rejection and an `edit markers` notice.
4. CLI-level tests for edit commands on simple-markdown.
5. Documentation: `README.md` (which currently states `edit attrs` is Obsidian-only), `docs/reference/` pages for edit commands and drivers, and the changelog.

Tasks 1-2 are independent of 3-4.

## Resolved Decisions
- One spec for both seeds: Q1 `default-applied`.
- `edit attrs` and `edit identification` supported; `edit markers` not applicable: Q2 `default-applied`.
- IDs written to frontmatter, no renames: Q3 `default-applied`.
- Formatting-preserving edits: Q4 `default-applied`.
- NBSP attributes error / contents warning: Q5 `default-applied`.
- NBSP check applies to simple-markdown as well: Q6 `answered` (overrides the default "out of scope").
- Localized warning wording: Q7 `default-applied`.
- NBSP in contents is a warning for all commands; parity with Obsidian edit capabilities: from seed feedback (Gate Input, questions 1 and 2).
- Discovery: the extractor-level edit support already exists, so the scope of the edit part is the command gate, tests and docs.
