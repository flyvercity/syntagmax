# Publishing Reference

Syntagmax can combine all project inputs into a single structured markdown document, preserving both artifact content and surrounding non-artifact text (headings, rationale, design notes, etc.).

## Command

```bash
syntagmax publish [RECORDS...] [--all] [--single] [--output <path-or-dir>] [--date-suffix]
```

### Parameters

| Parameter | Required | Description |
|-----------|----------|-------------|
| `RECORDS` | No* | One or more input record names to publish |
| `--all` | No* | Publish all input records |
| `--single` | No | Compile all published records sequentially into a single file |
| `--output <path-or-dir>` | No | Output directory or file path. Defaults to `<output_path>/publish/` (separate files) or `<output_path>/publish/published.md` (`--single`). |
| `--date-suffix` | No | Append `_<YYYY-MM-DD>` to output filenames (only valid without `--single`) |
| `--docx` | No | Convert output to DOCX via Pandoc |
| `--pdf` | No | Convert output to PDF via Pandoc |
| `--docx-template <path>` | No | Custom DOCX reference template (or `none` to disable) |

*Either `RECORDS` or `--all` must be provided.

### Behaviour

The publish command:
- Processes all input records from the project config
- Preserves non-artifact text blocks (context, rationale, notes) alongside requirements
- Renders each artifact in a normalised format: heading + body + metadata table
- Sorts files within each input record lexicographically by relative path

### Output Modes

- **Separate files** (default): Each record produces `<output_dir>/<RECORD_NAME>.md`
  - With `--date-suffix`: `<output_dir>/<RECORD_NAME>_<YYYY-MM-DD>.md`
- **Single file** (`--single`): All records compiled sequentially into one file at `--output`

### Examples

```bash
# Publish all records to separate files
syntagmax publish --all

# Publish specific records
syntagmax publish system-requirements software-requirements

# Single consolidated document
syntagmax publish --all --single --output ./reports/full-document.md

# With date suffix
syntagmax publish --all --date-suffix --output ./reports/
```

## DOCX/PDF Export (Pandoc Integration)

The `publish` command can optionally convert the generated Markdown to DOCX and/or PDF using [Pandoc](https://pandoc.org/).

```bash
# Publish all records and convert to Word
syntagmax publish --all --docx

# Publish consolidated document as PDF
syntagmax publish --all --single --pdf

# Produce both DOCX and PDF alongside Markdown
syntagmax publish --all --docx --pdf --output ./reports/

# Use a custom DOCX template (one-off override)
syntagmax publish --all --docx --docx-template ./templates/corporate.dotm

# Export without any template styling
syntagmax publish --all --docx --docx-template none
```

### Requirements

- Pandoc must be installed and available in your `PATH`.
- For PDF output, a LaTeX engine (e.g., `xelatex`, `pdflatex`) must also be installed.

### Behaviour

- The Markdown file (and copied images) are always generated first, regardless of conversion success.
- DOCX/PDF files are placed alongside the Markdown with the same base name (e.g., `rec1.md` → `rec1.docx`).
- If `--docx` or `--pdf` is requested and Pandoc is not found on `PATH` or conversion fails, the Markdown file is preserved and the command exits with code `69` (`EXTERNAL_TOOL_ERROR`).
- If duplicate explicit block IDs or extraction errors occur during publishing, the Markdown file is written and the command exits with code `1` (`VALIDATION_ERROR`). See [Exit Codes Reference](exit-codes.md).

## Publish Configuration Reference

Publishing configuration controls how artifacts and text blocks are rendered in the output document. It can be defined as either a YAML file (`publish.yaml` or `publish.yml`) or a TOML file (`publish.toml`), resolved in the following order:

1. **Per-record `publish` field** in `config.toml` — path is resolved relative to the base directory (the `base` setting in your config). If the file is not found, Syntagmax raises an error.
2. **Top-level `publish` field** in `config.toml` — a global publish config path, resolved relative to the config file's directory (`.syntagmax/`). Used for all records that don't specify their own. If the file is not found, Syntagmax raises an error.
3. **`.syntagmax/` directory** — auto-discovers `publish.yaml`, `publish.yml`, or `publish.toml` in the `.syntagmax/` project directory (where `config.toml` lives).
4. **All-default rendering** — if no file exists at any location.

If both a YAML variant and a TOML variant exist in `.syntagmax/`, Syntagmax raises an error. Use only one format.

> **Note:** The base directory is determined by the `base` field in `config.toml`, resolved relative to the config file's location. For example, if your config is at `.syntagmax/config.toml` with `base = ".."`, the base directory is the project root (one level above `.syntagmax/`). Per-record `publish` paths are resolved relative to the base directory; the top-level `publish` and auto-discovery use the config file's directory (`.syntagmax/`).

### Linking a Custom Publish Config

The `publish` field in an input record specifies a path relative to the base directory:

```toml
[[input]]
name = "system-requirements"
dir = "SYS"
driver = "obsidian"
atype = "SYS"
publish = "publish-sys-reqs.yaml"  # resolved relative to base directory
```

If the file does not exist at the resolved path, Syntagmax raises a fatal error (it will not silently fall back to defaults).

### Global Publish Config

To apply a single publish configuration to all records without repeating the path in each `[[input]]` block, use the top-level `publish` field:

```toml
base = ".."
publish = "publish.yaml"

[[input]]
name = "system-requirements"
dir = "SYS"
driver = "obsidian"
atype = "SYS"

[[input]]
name = "software-requirements"
dir = "SRS"
driver = "obsidian"
atype = "SRS"
```

The path is resolved relative to the config file's directory (i.e. `.syntagmax/`). Per-record `publish` overrides the global setting for that record.

### Full Schema (YAML)

```yaml
start_level: 1
remove_numeric_prefixes_in_headers: true
include_plain_text: true
contents_marker: "_contents_"
table-spacer: 1

render:
  REQ:
    - type: table
      spacer: 2
      attributes:
        - id:
            alias: "Identifier"
        - parent:
            alias: "Parent"
    - type: text
      mode: block
      attributes:
        - contents:
            alias: "Requirement"
  COM:
    - type: text
      mode: block
      alias: "Comment"

docx-template:
  default-template: "templates/corporate.dotm"
  overrides:
    system-requirements: "templates/sys-template.dotm"
    implementation: "none"
```

### Full Schema (TOML)

```toml
start_level = 1
remove_numeric_prefixes_in_headers = true
include_plain_text = true
contents_marker = "_contents_"
table_spacer = 1

[[render.REQ]]
type = "table"
spacer = 2

[[render.REQ.attributes]]
[render.REQ.attributes.id]
alias = "Identifier"

[[render.REQ.attributes]]
[render.REQ.attributes.parent]
alias = "Parent"

[[render.REQ]]
type = "text"
mode = "block"

[[render.REQ.attributes]]
[render.REQ.attributes.contents]
alias = "Requirement"

[[render.COM]]
type = "text"
mode = "block"
alias = "Comment"

[docx-template]
default-template = "templates/corporate.dotm"

[docx-template.overrides]
system-requirements = "templates/sys-template.dotm"
implementation = "none"
```

### Global Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `start_level` | int | `1` | Starting heading level offset in the output document |
| `remove_numeric_prefixes_in_headers` | bool | `true` | Strip leading numeric prefixes from all headings: Markdown headings in text, directory/file names, and record names |
| `include_plain_text` | bool | `true` | Include plain (non-artifact) text in the output |
| `contents_marker` | string | `_contents_` | Filename marker for content files (headingless rendering) |
| `table_spacer` / `table-spacer` | int | `1` | Number of visible blank lines to prepend before tables (0–20). Applies to both custom table sections and fallback metadata tables. Each unit produces one `&nbsp;` paragraph line. |

### Path Headings

During publishing, each file's relative path (within the input record's directory) is decomposed into nested headings. Directory components become headings at progressively deeper levels, with the file stem (extension stripped) as the deepest heading before the file's content blocks.

**Behaviour:**
- The record's configured `dir` prefix is stripped from file paths before decomposition.
- When publishing multiple records together (`--all` or multiple named records with `--single`), the record name appears as a top-level heading at `start_level`. Path headings start one level below.
- When publishing a single record, no record name heading is emitted. Path headings start at `start_level`.
- Shared directory prefixes between consecutive files are not repeated — a directory heading is emitted only when entering a new directory.
- All heading levels are capped at 6 (the maximum Markdown heading depth).
- If `remove_numeric_prefixes_in_headers` is enabled, numeric prefixes (e.g., `01-`, `2.1 `) are stripped from directory names, file names, and the record name.

**Example:**

Given input files `SYS/01-Intro/02-Overview.md` and `SYS/01-Intro/03-Scope.md` with record `dir = "SYS"`, `start_level = 1`, `remove_numeric_prefixes_in_headers = true`, published as a single record:

```markdown
# Intro

## Overview

(content blocks...)

## Scope

(content blocks...)
```

### Content Files (Headingless Rendering)

By default, every file in a record produces a heading from its filename stem. Sometimes you want a file's content to appear directly as body text for its parent directory, without generating a separate heading. Files whose stem matches the `contents_marker` option (case-insensitive) are treated as **content files**.

**Configuration:**

```yaml
contents_marker: "_contents_"   # default
```

**Behaviour:**
- A file whose stem exactly matches the marker (e.g., `_contents_.md`, `_CONTENTS_.md`) does not produce a filename heading.
- The file's content renders at the parent directory's body level — the same heading depth where a sibling file's heading would appear.
- Content files sort normally alongside sibling files (alphabetically by path). This lets you control placement using standard naming (e.g., `00_contents_.md` to appear first, or `_contents_.md` to appear in natural alphabetical position).
- The marker must be a non-empty string without directory separators (`/`, `\`).

**Example:**

Given files in record dir `SYS`:
- `SYS/Chapter/_contents_.md` — contains "This chapter introduces..."
- `SYS/Chapter/Requirements.md` — contains requirements

Published as a single record with default settings:

```markdown
# Chapter

This chapter introduces...

## Requirements

(content blocks...)
```

Without the content file feature, the output would have been:

```markdown
# Chapter

## _contents_

This chapter introduces...

## Requirements

(content blocks...)
```

### Render Section

The `render` section maps artifact types and block markers to rendering rules. Keys correspond to artifact types (e.g., `REQ`, `SYS`) or fragment markers (e.g., `COM`, `NOTE`).

#### Artifact Render Configuration

Each artifact type is rendered as an ordered list of sections. Each section is either `table` or `text`:

```yaml
render:
  REQ:
    - type: table
      attributes:
        - id:
            alias: "Identifier"
        - parent:
            alias: "Parent Requirement"
    - type: text
      mode: block
      attributes:
        - contents:
            alias: "Requirement Text"
```

**Section types:**

| Type | Description |
|------|-------------|
| `table` | Renders attributes as a table (attribute aliases as column headers). Supports an optional `spacer` field (int, 0–20) to override the global `table_spacer` for this section. |
| `text` | Renders attributes as formatted text with aliases as captions |

**Text mode:**

| Mode | Layout |
|------|--------|
| `block` | `**Alias**` on one line, value on the next (separated by blank line) |
| `inline` | `**Alias**: Value` on a single line |

**Attribute definitions:**
- Attribute names must match metamodel fields (case-insensitive lookup).
- `alias` specifies the display name (column header for tables, caption for text).

#### Marker Render Configuration

Text blocks with markers use a simplified text section:

```yaml
render:
  COM:
    - type: text
      mode: block
      alias: "Comment"
```

#### Fallback Rendering

Artifact types or markers without a `render` entry use the default format:
- Heading with the artifact ID
- Body text (contents)
- Metadata table (field/value for all fields except `id` and `contents`)

#### Markdown Layout Rules

- Attribute and marker aliases are wrapped in bold: `**Alias**`
- Block mode: `**Alias**\n\nValue`
- Inline mode: `**Alias**: Value`
- A single blank line separates adjacent sections and blocks

### DOCX Template Configuration

By default, Syntagmax applies a bundled reference document (`template.dotm`) when converting to DOCX via Pandoc's `--reference-doc` flag. This controls styles, headers, footers, and page layout in the output.

Templates are configured in the `docx-template` section of `publish.yaml`:

```yaml
docx-template:
  default-template: "templates/corporate.dotm"
  overrides:
    system-requirements: "templates/sys-template.dotm"
    implementation: "none"
```

| Field | Description |
|-------|-------------|
| `default-template` | Path to the default template (relative to the config directory), or `"none"` to disable |
| `overrides` | Per-record template overrides (record name → path or `"none"`) |

**Resolution order:**

1. `--docx-template` CLI option (overrides everything)
2. Per-record override in `docx-template.overrides.<record_name>`
3. `docx-template.default-template`
4. Bundled `template.dotm` (if no configuration is specified)

Setting a template value to `"none"` at any level disables the reference document for that record, producing a plain Pandoc conversion without styling.

## Error Handling

- Error if neither records nor `--all` is provided.
- Error if a named record does not exist in the project config.
- Error if `--date-suffix` is combined with `--single`.
