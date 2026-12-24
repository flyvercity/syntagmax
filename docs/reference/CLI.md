# CLI Reference

Complete reference for the `syntagmax` command-line interface.

## Entry Point

```
syntagmax [OPTIONS] COMMAND [ARGS]...
```

The CLI is invoked as `syntagmax`. All commands share a set of global options that must appear **before** the command name.

## Global Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--log LEVEL` | Choice: `debug`, `info`, `warning`, `error`, `silent` | `info` | Set console log verbosity |
| `--warnings-as-errors / --no-warnings-as-errors` | Flag | off | Treat warnings as fatal errors (exit code `77` when no higher-priority error occurred) |
| `--render-tree` | Flag | off | Include the artifact tree in the analysis report |
| `--cwd PATH` | Path | current dir | Change the working directory before executing |
| `--no-git` | Flag | off | Skip git history extraction |
| `--lang CODE` | String | from config | Override output language for reports |
| `--json` | Flag | off | Emit machine-readable JSON reports for `analyze`, `change report` and `trace` (rejected by `publish`; ignored by other commands). See [JSON output](json-output.md) |
| `--version` | Flag | — | Show version and exit |
| `--help` | Flag | — | Show help and exit |

### Examples

```bash
# Run with debug logging
syntagmax --log debug analyze

# Change working directory and render tree
syntagmax --render-tree --cwd ./my-project analyze

# Skip git integration for faster analysis
syntagmax --no-git analyze

# Output report to stdout
syntagmax --render-tree analyze --output console

# Treat warnings as errors
syntagmax --warnings-as-errors analyze
```

---

## Commands

### `init`

Initialise a new Syntagmax project in the current (or `--cwd`) directory.

```
syntagmax init
```

Creates a `.syntagmax/` directory containing:
- `config.toml` — template configuration file
- `project.syntagmax` — basic metamodel definition

It also creates the `REQ/` input directory with one example artifact (`REQ-001.md`) if the directory is empty or missing, so `syntagmax analyze` succeeds right after `init`.

**No additional options or arguments.**

#### Example

```bash
syntagmax init
syntagmax --cwd ./new-project init
```

---

### `analyze`

Run the analysis pipeline on the project.

```
syntagmax analyze [OPTIONS] [STEP]
```

#### Arguments

| Argument | Required | Default | Description |
|----------|----------|---------|-------------|
| `STEP` | No | `metrics` | Target analysis step. Syntagmax resolves and executes all dependencies automatically. |

Available steps (in dependency order):

| Step | Description |
|------|-------------|
| `extract` | Extract artifacts from source files |
| `tree` | Build and validate the artifact tree |
| `impact` | Perform impact analysis (requires git history) |
| `metrics` | Calculate project metrics and coverage |

#### Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--output PATH` | String | `<output_path>/report.md` (`report.json` with `--json`) | Report output file path (use `console` for stdout) |
| `--allow-dirty-worktree` | Flag | off | Allow analysis on a dirty git worktree |
| `--suppress-tracing` | Flag | off | Suppress tracing model errors |
| `--tasks` | Flag | off | Enable task generation (overrides `tasks_enabled` in config) |

#### JSON output

With the global `--json` flag the report is written as JSON (`report.json`) instead of Markdown, or printed to stdout as a single JSON document with `--output console`. The exit status is the same as in Markdown mode. See [JSON output](json-output.md).

#### Exit status

The report (or console output) and the summary line are produced first. The process then exits with code `1` (`VALIDATION_ERROR`) if the report contains errors, and `0` otherwise. Errors suppressed by `--suppress-tracing` do not count. Warnings do not affect the exit code unless `--warnings-as-errors` is active (in which case a warning-only run exits with code `77`; validation errors `1` take precedence over `77`). See [Exit Codes Reference](exit-codes.md).

#### Examples

```bash
# Run full analysis (up to metrics) with default config
syntagmax analyze

# Run only extraction
syntagmax analyze extract

# Run impact analysis with a custom config file
syntagmax -f custom-config.toml analyze impact

# Suppress tracing errors during tree validation
syntagmax analyze --suppress-tracing tree

# Force task generation from impact analysis (overrides config)
syntagmax analyze --tasks impact

# Combine with global options
syntagmax --render-tree analyze --output console
```

---

### `publish`

Publish project inputs to structured Markdown documents, with optional DOCX/PDF export via Pandoc.

```
syntagmax publish [OPTIONS] [RECORDS...]
```

> The global `--json` flag is not supported by `publish` (a published document is Markdown, not a report); the command fails with exit code `2` (`USAGE_ERROR`). If duplicate explicit block IDs or extraction errors occur, Markdown is written first and `publish` exits with code `1` (`VALIDATION_ERROR`). If `--docx` or `--pdf` is requested and Pandoc is missing or conversion fails, `publish` exits with code `69` (`EXTERNAL_TOOL_ERROR`).

#### Arguments

| Argument | Required | Description |
|----------|----------|-------------|
| `RECORDS` | No* | Names of input records to publish. *Required unless `--all` is specified. |

#### Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--all` | Flag | off | Publish all input records defined in config |
| `--single` | Flag | off | Compile all selected records into a single file |
| `--output PATH` | Path | `.syntagmax/outputs/publish/` (multi) or `.syntagmax/outputs/publish/published.md` (single) | Output directory (multi-file) or file path (single) |
| `--date-suffix` | Flag | off | Append date suffix (`YYYY-MM-DD`) to filenames. Cannot be combined with `--single`. |
| `--docx` | Flag | off | Convert output to DOCX via Pandoc |
| `--pdf` | Flag | off | Convert output to PDF via Pandoc |
| `--docx-template PATH` | String | from `publish.yaml` | Override DOCX reference template path. Use `"none"` to disable. |
| `--pre-filter NAME` | String | — | Run a named pre-publishing block filter plugin |

#### Examples

```bash
# Publish all records to separate files
syntagmax publish --all

# Publish specific records
syntagmax publish requirements system-requirements

# Single consolidated document
syntagmax publish --all --single

# Publish with DOCX and PDF export
syntagmax publish --all --single --docx --pdf

# Custom output path with date suffix
syntagmax publish --all --output ./reports/ --date-suffix

# Use a custom DOCX template
syntagmax publish --all --single --docx --docx-template ./templates/ref.docx

# Disable DOCX template
syntagmax publish --all --single --docx --docx-template none

# Pre-filter blocks via plugin before publishing
syntagmax publish --all --pre-filter my-filter-plugin

# Custom config file
syntagmax -f ./custom/config.toml publish --all
```

---

### `trace`

Export traceability matrix as CSV or TSV.

```
syntagmax trace [OPTIONS]
```

With the global `--json` flag the matrix is written as JSON instead (`--delimiter` is ignored; trace plugins are not affected). See [JSON output](json-output.md).

Uses left outer join semantics — every lead artifact appears even if it has no links to the target type.

#### Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--child TYPE` | String | **required** | Artifact type of the child (e.g., `REQ`) |
| `--parent TYPE` | String | **required** | Artifact type of the parent (e.g., `SYS`) |
| `--forward / --reverse` | Flag pair | `--forward` | Direction: forward (child→parent) or reverse (parent→child) |
| `--attribute NAME` | String (repeatable) | — | Additional lead artifact attributes to include as columns |
| `--flat` | Flag | off | Combine multiple linked IDs into semicolon-separated values |
| `--delimiter CHAR` | String | `,` (auto `\t` for `.tsv`) | Column delimiter |
| `--output PATH` | String | `<output_path>/trace/trace-<child>-<parent>-<date>.csv` (`.json` with `--json`) | Output file path. Use `console` for stdout. |

#### Plugin-Based Export

Trace export can be delegated to plugins via the `[trace]` config section in `config.toml`. See the [Plugins Reference](plugins.md) for the full hook API and `TraceMatrix` data model.

```toml
[trace]
plugins = ["tsv-export"]
```

When `trace.plugins` is non-empty, all listed plugins run sequentially — each receives the same trace matrix. When the list is empty (or the `[trace]` section is absent), the built-in CSV/TSV writer is used.

#### Forward vs Reverse

- **Forward** (default): Lead artifacts are children. Each row shows a child ID and its linked parent ID(s).
- **Reverse**: Lead artifacts are parents. Each row shows a parent ID and its linked child ID(s).

#### Flat Mode

Without `--flat`, a child with multiple parents produces one row per link. With `--flat`, all linked IDs are combined into a single semicolon-separated cell.

#### Examples

```bash
# Forward matrix (REQ → SYS) as CSV
syntagmax trace --child REQ --parent SYS

# Reverse matrix with extra attributes
syntagmax trace --child REQ --parent SYS --reverse --attribute title --attribute status

# Flat mode, TSV output (delimiter auto-detected from extension)
syntagmax trace --child REQ --parent SYS --flat --output .syntagmax/outputs/trace.tsv

# Explicit tab delimiter
syntagmax trace --child REQ --parent SYS --delimiter '\t'

# Export to stdout
syntagmax trace --child REQ --parent SYS --output console

# Custom config
syntagmax trace --child REQ --parent SYS -f ./custom/config.toml
```


### `change`

Change analysis commands group.

```
syntagmax change COMMAND [OPTIONS]
```

#### Subcommands

- [`report`](#change-report) — Generate change report between two revisions
- [`baseline`](#change-baseline) — Create a baseline tag across all affected repositories

---

### `change report`

Generate a change report comparing artifacts between two Git revisions.

```
syntagmax change report [OPTIONS]
```

#### Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--base REV` | String | **required** | Base Git revision (commit, tag, branch, HEAD, HEAD~N, or `working`) |
| `--target REV` | String | **required** | Target Git revision |
| `--output PATH` | String | `.syntagmax/outputs/change/` | Output directory or `console` for stdout (with `--json`, `--single` accepts a file path) |
| `--include-non-artifact` | Flag | off | Include non-artifact text block changes |
| `--single` | Flag | off | Generate a single consolidated report across all input records |
| `--summary` | Flag | off | Generate abbreviated summary report (no content or attribute diffs) |
| `-f, --config-file PATH` | Path | `.syntagmax/config.toml` | Path to config file |

#### Summary Mode

When `--summary` is active, the report contains only:

- Repository information (base/target revision, timestamp, record name)
- Summary statistics table (files changed, artifacts added/modified/removed)
- Per-file breakdown listing changed objects by ID and text fragment line ranges

The following are omitted: object text content, attribute change tables, link changes, text fragment content, Previous/Current comparison blocks, and fallback plain-text diffs.

Summary reports use the filename suffix `-summary` (e.g. `requirements-abc1234-to-def5678-20260715-summary.md`).

#### Binary/Sidecar Artifacts

Sidecar-managed binary artifacts (images, diagrams) are automatically included in change reports. For each sidecar artifact, the report shows:

- SHA-256 hash comparison of the primary binary file
- File size at both revisions
- Pixel dimensions (when the optional `Pillow` dependency is installed via `pip install syntagmax[images]`)
- Sidecar metadata (YAML attribute) changes

The binary content property table is only rendered when the file content actually changed. Metadata-only changes (sidecar YAML edits without binary modification) show only the attribute changes table.

#### Output Filenames

- Per-record: `<section>-<base_rev>-to-<target_rev>-<YYYYMMDD>.md`
- Consolidated (`--single`): `change-<base_rev>-to-<target_rev>-<YYYYMMDD>.md`
- Summary variants append `-summary` before `.md`

#### Examples

```bash
# Compare last commit against current HEAD
syntagmax change report --base HEAD~1 --target HEAD

# Compare two tags
syntagmax change report --base v1.2.0 --target v1.3.0

# Quick summary overview
syntagmax change report --summary --base v1.2.0 --target v1.3.0

# Summary to stdout
syntagmax change report --summary --base HEAD~1 --target HEAD --output console

# Include text block changes in summary
syntagmax change report --summary --include-non-artifact --base HEAD~1 --target HEAD

# Single consolidated report
syntagmax change report --single --base release --target develop

# Compare against uncommitted working directory changes
syntagmax change report --base HEAD --target working
```

---

### `change baseline`

Create a consistent annotated git tag across all repositories that input records point to. Useful for marking baseline snapshots in multi-repo requirement projects.

```
syntagmax change baseline [OPTIONS] TAG_NAME
```

#### Arguments

| Argument | Required | Description |
|----------|----------|-------------|
| `TAG_NAME` | Yes | Tag name to create in all discovered repositories |

#### Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `-m, --message TEXT` | String | `Baseline created by Syntagmax` | Tag annotation message |
| `--force` | Flag | off | Overwrite existing tags |
| `--dry-run` | Flag | off | Preview actions without creating tags |

#### Behaviour

- Discovers all distinct git repositories from input records' base directories
- Validates that all discovered repos lie within the project base directory
- Refuses to proceed if any repo has uncommitted changes or untracked files
- Validates tag name against optional `tag_pattern` regex from `[baseline]` config section
- Checks for existing tags — errors unless `--force` is set
- Creates annotated tags at HEAD in each repo
- Atomic: if tag creation fails in any repo, tags already created in this run are rolled back
- Prints a push reminder after successful tagging

#### Dry Run

When `--dry-run` is active, the command prints the planned tag name, message, and list of repositories with their current HEAD commits, then exits without creating any tags.

#### Examples

```bash
# Create a baseline tag in all repos
syntagmax change baseline v1.0.0

# Custom annotation message
syntagmax change baseline v1.0.0 -m "Release 1.0.0 baseline"

# Preview what would happen
syntagmax change baseline v1.0.0 --dry-run

# Overwrite existing tags
syntagmax change baseline v1.0.0 --force

# Use a custom config file
syntagmax change baseline v2.0.0 -f ./custom/config.toml
```

---

### `edit`

Project editing commands group.

```
syntagmax edit COMMAND [OPTIONS]
```

#### Subcommands

- [`identification`](#edit-identification) — Assign or update artifact IDs
- [`attrs`](#edit-attrs) — Bulk attribute manipulation
- [`markers`](#edit-markers) — Fragment marker management

---

### `edit identification`

Assign or update artifact IDs according to a schema.

```
syntagmax edit identification [OPTIONS] [CONFIG_PATH]
```

#### Arguments

| Argument | Required | Default | Description |
|----------|----------|---------|-------------|
| `CONFIG_PATH` | No | `.syntagmax/config.toml` | Path to the project configuration file |

#### Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--all` | Flag | off | Process all artifacts. Either `--all` or `--atype` is required. |
| `--atype TYPE` | String | — | Process only artifacts of the specified type |
| `--force` | Flag | off | Renumber all artifacts from 1, ignoring existing valid IDs |
| `--dry-run` | Flag | off | Preview changes without modifying files |

#### Behaviour

**Schema resolution order:**

For each artifact, the ID schema is resolved in this order:
1. If the artifact's current ID contains a template (literal `{num}` or `{atype}` macros), use it as the schema.
2. If the metamodel defines a schema for the artifact's type (`id is TYPE as SCHEMA`), use it.
3. Otherwise, fall back to `{atype}-{num:3}`.

**Algorithm overview:**

The command uses a two-pass algorithm:
- **Pass 1 (max extraction):** Scans all artifacts sorted by location. For each artifact whose ID matches the resolved schema regex, extracts the numeric portion and tracks the maximum number per artifact type.
- **Pass 2 (renumber):** Assigns new sequential IDs starting from `max + 1` (or from 1 with `--force`).

**Which artifacts are renumbered:**

| Mode | Renumbered | Preserved |
|------|-----------|-----------|
| Without `--force` | Absent (`<undefined>`), empty, or template IDs only | All IDs matching the resolved schema |
| With `--force` | All artifacts | None |

Artifacts whose type's resolved schema contains no `{num}` macro are skipped entirely (cannot be sequenced).

**Padding semantics:**

`{num:N}` means "at least N digits":
- Schema `REQ-{num:3}` matches `REQ-001`, `REQ-012`, and `REQ-1234` (all have ≥3 digits).
- Generated IDs are zero-padded to at least N digits. If the counter exceeds N digits naturally (e.g., counter=1000 with N=3), the number is not truncated.

**Per-type isolation:**

Counters and max-number tracking are scoped per artifact type. `REQ` and `SYS` are numbered independently.

**Summary statistics:**

The command prints a summary at the end: `Preserved N valid IDs. Renumbered M artifacts. Total: N+M.`
If duplicate valid IDs are detected, a warning listing the duplicates is printed.

**Single `{num}` macro constraint:**

Each schema may contain at most one `{num}` (or `{num:N}`) macro. If a template ID used as a schema contains multiple `{num}` macros, the command fails before making any changes.

**Worked example (normal mode):**

```
Given artifacts (sorted by location):
  file-a.md: REQ-002 (valid), <undefined>, REQ-005 (valid)
  file-b.md: REQ-{num:3} (template), <undefined>
Metamodel schema: REQ-{num:3}

Pass 1: max(REQ) = max(2, 5) = 5
Pass 2: counter starts at 6
  - <undefined> (file-a) → REQ-006
  - REQ-{num:3} (file-b) → REQ-007
  - <undefined> (file-b) → REQ-008

Result: REQ-002, REQ-005 preserved. REQ-006, REQ-007, REQ-008 assigned.
Summary: Preserved 2 valid IDs. Renumbered 3 artifacts. Total: 5.
```

**Worked example (`--force` mode):**

```
Same input, with --force:
Pass 2: counter starts at 1, ALL renumbered in sort order:
  REQ-001, REQ-002, REQ-003, REQ-004, REQ-005

Summary: Preserved 0 valid IDs. Renumbered 5 artifacts. Total: 5.
```

#### Examples

```bash
# Assign IDs to all artifacts
syntagmax edit identification --all

# Process only REQ artifacts
syntagmax edit identification --atype REQ

# Force renumber all from 1
syntagmax edit identification --all --force

# Dry run to preview changes
syntagmax edit identification --all --dry-run

# Specify a custom config path
syntagmax edit identification --all ./custom/config.toml
```

---

### `edit attrs`

Add, remove, or replace attributes on artifacts in bulk. Supported drivers: `obsidian` and `simple-markdown`. Sections using any other driver are rejected.

For `simple-markdown` sections, attributes are edited in the YAML frontmatter (`--type attr`). `--type field` is rejected because the driver has no inline fields. Frontmatter comments, quote style, key order, line endings (LF or CRLF), a UTF-8 BOM, and the body are preserved.

```
syntagmax edit attrs [OPTIONS]
```

#### Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `-o, --operation` | Choice: `add`, `del`, `replace` | `add` | Operation to perform |
| `-t, --type` | Choice: `attr`, `field` | `attr` | Target: `attr` (YAML frontmatter) or `field` (inline `[FIELD]`) |
| `-n, --name NAME` | String | — | Attribute name. Omit for `add` to add all mandatory metamodel attributes. |
| `-l, --value VALUE` | String | `TBD` (for add) | Attribute value |
| `-s, --section NAME` | String | **required** | Input record name to operate on |
| `--csv PATH` | Path | — | CSV file for per-artifact value lookup |
| `--csv-id-column NAME` | String | `id` | CSV column for artifact ID matching |
| `--csv-value-column NAME` | String | `value` | CSV column for attribute value |
| `-d, --csv-delimiter CHAR` | String | `,` | CSV column delimiter |
| `--dry-run` | Flag | off | Preview changes without modifying files |

#### Operation Behaviour

| Operation | Behaviour |
|-----------|-----------|
| `add` | Adds the attribute to artifacts that do not already have it. Uses `TBD` as default value. |
| `del` | Removes the attribute wherever it exists; no-op otherwise. |
| `replace` | Updates existing values in place (preserving field position); appends if missing. |

#### Validation Rules

- `--name` is **required** for `del` and `replace` operations.
- `--value` or `--csv` is **required** for `replace`.
- Cannot specify `--value` without `--name` for metamodel-driven add.

#### CSV Mapping

When `--csv` is provided, values are looked up per artifact:
- The `--csv-id-column` is matched against artifact IDs.
- The `--csv-value-column` provides the replacement value.
- `--value` serves as a fallback for unmatched IDs.

#### Examples

```bash
# Add all missing mandatory attributes (from metamodel) with TBD
syntagmax edit attrs -s software-requirements --dry-run

# Add 'owner' attribute with TBD to all artifacts in a section
syntagmax edit attrs -s system-requirements -n owner

# Add with a specific value
syntagmax edit attrs -s requirements -n status -l draft

# Replace attribute value across a section
syntagmax edit attrs -s requirements -o replace -n status -l active

# Remove an attribute
syntagmax edit attrs -s system-requirements -o del -n verified

# Import values from a CSV file
syntagmax edit attrs -s requirements -o replace -n doors_id \
  --csv mapping.csv --csv-id-column ext_id --csv-value-column doors_id -l UNKNOWN

# Operate on inline fields instead of YAML attributes
syntagmax edit attrs -s requirements -o add -t field -n PRIORITY -l HIGH

# Use a custom config and preview
syntagmax edit attrs -f custom-config.toml -s reqs -o replace -n status -l active --dry-run
```

---

### `edit markers`

Fragment marker management commands group.

```
syntagmax edit markers COMMAND [OPTIONS]
```

#### Subcommands

- [`renumber`](#edit-markers-renumber) — Assign sequential numeric IDs to unmarked fragment blocks

---

### `edit markers renumber`

Assign sequential numeric IDs to non-artifact marked text blocks (e.g., `[COM]`, `[NOTE]`) that don't already have explicit IDs. Numbering is independent per marker type and starts from `max_existing + 1` (or 1 if none exist).

```
syntagmax edit markers renumber [OPTIONS] [CONFIG_PATH]
```

#### Arguments

| Argument | Required | Default | Description |
|----------|----------|---------|-------------|
| `CONFIG_PATH` | No | `.syntagmax/config.toml` | Path to the project configuration file |

#### Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--all` | Flag | off | Renumber across all input records. Either `--all` or `--section` is required. |
| `--section NAME` | String | — | Restrict renumbering to a specific input record |
| `--marker NAME` | String | — | Only renumber blocks of a specific marker type |
| `--dry-run` | Flag | off | Show planned changes without modifying files |

#### Behaviour

- Only input records using the Obsidian driver with configured `markers` are processed.
- Targeting a section that uses another driver with `--section` prints a "not applicable" notice and changes nothing.
- Existing explicit IDs (numeric or non-numeric) are never modified.
- New IDs are plain integers written into the opening tag: `[COM]` → `[COM 3]`.
- The original casing of the marker name is preserved: `[com]` → `[com 3]`.
- The closing tag `[/MARKER]` is never modified.
- All three marker formats (closed paired, unclosed paired, line-prefix) are supported.
- Files are written with Unix-style line endings (LF).
- ID numbering is shared across files within the targeted records (global max per marker type).

#### Examples

```bash
# Renumber all unmarked blocks across the project
syntagmax edit markers renumber --all

# Dry-run to preview changes
syntagmax edit markers renumber --all --dry-run

# Only renumber COM markers in a specific section
syntagmax edit markers renumber --section system-requirements --marker COM

# Using a custom config path
syntagmax edit markers renumber --all .syntagmax/config.toml
```

---

### `mcp`

MCP server management commands group.

```
syntagmax mcp COMMAND [OPTIONS]
```

#### Subcommands

- [`run`](#mcp-run) — Start the MCP server

---

### `mcp run`

Start the Model Context Protocol (MCP) server.

```
syntagmax mcp run [OPTIONS] CONFIG_PATH
```

#### Arguments

| Argument | Required | Description |
|----------|----------|-------------|
| `CONFIG_PATH` | Yes | Path to the project configuration file |

#### Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--host HOST` | String | `127.0.0.1` | Host address for SSE transport |
| `--port PORT` | Integer | `8000` | Port for SSE transport |
| `--sse-path PATH` | String | `/` | URL path for the SSE stream |
| `--transport` | Choice: `stdio`, `sse` | `stdio` | MCP transport to use |

#### MCP Tools

The server exposes:
- `list_artifacts` — List all artifacts in the system
- `search_artifacts` — Search requirements by keyword
- `get_artifact_content` — Fetch full details of a specific requirement (including traceability)

#### Examples

```bash
# Start with stdio transport (default, for local MCP clients)
syntagmax mcp run .syntagmax/config.toml

# Start with SSE transport on custom port
syntagmax mcp run .syntagmax/config.toml --transport sse --port 9000

# Custom host and path
syntagmax mcp run .syntagmax/config.toml --transport sse --host 0.0.0.0 --port 8080 --sse-path /mcp
```

#### Client Configuration

For MCP clients supporting SSE:

```json
{
  "mcpServers": {
    "syntagmax": {
      "url": "http://127.0.0.1:8000/sse"
    }
  }
}
```

---

### `schema`

Schema generation commands group.

```
syntagmax schema COMMAND
```

#### Subcommands

- [`publish`](#schema-publish) — Generate JSON Schema for publishing configuration
- [`config`](#schema-config) — Generate JSON Schema for project configuration

---

### `schema publish`

Generate and print the JSON Schema for the publishing configuration (`publish.yaml`).

```
syntagmax schema publish
```

**No options.** Outputs JSON to stdout.

#### Example

```bash
# Print schema to stdout
syntagmax schema publish

# Save to file
syntagmax schema publish > publish-schema.json
```

---

### `schema config`

Generate and print the JSON Schema for the main project configuration (`config.toml`).

```
syntagmax schema config
```

**No options.** Outputs JSON to stdout.

#### Example

```bash
# Print schema to stdout
syntagmax schema config

# Save to file
syntagmax schema config > config-schema.json
```

---

### `ci`

Configure CI/CD pipelines commands group.

```
syntagmax ci [OPTIONS] COMMAND [ARGS]...
```

#### Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `--target CHOICE` | Choice: `github`, `gitlab` | `github` | CI/CD target platform |

#### Subcommands

- `install` — Install CI configuration files

---

### `ci install`

Install CI/CD workflow/pipeline configuration files.

```
syntagmax ci [--target TARGET] install COMMAND [OPTIONS]
```

#### Subcommands

- [`analyze`](#ci-install-analyze) — Install CI workflow for the analyze command
- [`publish`](#ci-install-publish) — Install CI workflow for the publish command

---

### `ci install analyze`

Generates and writes a manually-triggered CI configuration to run the project's analysis pipeline and upload the report as an artifact (the report is uploaded even when `analyze` fails with exit code 1).

```
syntagmax ci [--target TARGET] install analyze
```

**Target-specific output paths:**
- **GitHub**: `.github/workflows/syntagmax-analyze.yml`
- **GitLab**: `.gitlab-ci.yml`

#### Examples

```bash
# Generate GitHub Actions workflow for analysis (default)
syntagmax ci install analyze

# Generate GitLab CI/CD configuration for analysis
syntagmax ci --target gitlab install analyze
```

---

### `ci install publish`

Generates and writes a manually-triggered CI configuration to run the publish command (`publish --all --single`) and upload the compiled document as an artifact.

```
syntagmax ci [--target TARGET] install publish
```

**Target-specific output paths:**
- **GitHub**: `.github/workflows/syntagmax-publish.yml`
- **GitLab**: `.gitlab-ci.yml`

#### Examples

```bash
# Generate GitHub Actions workflow for publishing (default)
syntagmax ci install publish

# Generate GitLab CI/CD configuration for publishing
syntagmax ci --target gitlab install publish
```

---

## Exit Codes

Each non-successful failure class returns a distinct numerical exit code. For the complete specification, command-by-command matrix, and scripting patterns, see the [Error Behaviour and Exit Codes Reference](exit-codes.md).

| Code | Class | Condition |
|-----:|-------|-----------|
| `0` | `OK` | Success |
| `1` | `VALIDATION_ERROR` | Domain/artifact validation or extraction errors (`analyze`, `publish`, `trace`, `edit attrs`, `edit identification`, `mcp run`) |
| `2` | `USAGE_ERROR` | Invalid CLI syntax, bad option value, or incompatible flag combination |
| `65` | `DATA_ERROR` | Malformed runtime input data (CSV, impact task), failed post-edit integrity check, or non-empty `init --example` directory |
| `66` | `GIT_ERROR` | Git repository, worktree, revision, or baseline tagging failure |
| `69` | `EXTERNAL_TOOL_ERROR` | External executable (`pandoc` or AI agent) not found, timed out, or exited non-zero |
| `70` | `INTERNAL_ERROR` | Unhandled internal software error or incomplete installation |
| `74` | `IO_ERROR` | Filesystem read/write or permission error |
| `76` | `PLUGIN_ERROR` | Plugin discovery, import, missing hook, or hook execution/contract failure |
| `77` | `WARNINGS_ERROR` | Warnings promoted to fatal error via `--warnings-as-errors` / `warnings_as_errors = true` |
| `78` | `CONFIG_ERROR` | Missing or invalid configuration, metamodel, publish config, DOCX template, AI agent registry, or target section/driver |
| `130` | `INTERRUPTED` | Interrupted by user (`Ctrl+C` / `SIGINT`) |

---

## Environment

- **Python**: Requires Python 3.13+
- **Pandoc**: Required for `--docx` and `--pdf` conversion (must be in PATH)
- **Git**: Required unless `--no-git` is used
- **Working directory**: Commands operate relative to the current directory or the path set via `--cwd`
- **Configuration**: Default config path is `.syntagmax/config.toml` for all commands

---

## Command Tree

```
syntagmax
├── init [--example]
├── analyze [STEP]
├── publish [RECORDS...]
├── trace
├── change
│   ├── report
│   └── baseline
├── edit
│   ├── identification [CONFIG_PATH]
│   ├── attrs
│   └── markers
│       └── renumber [CONFIG_PATH]
├── ai
│   └── verify TASK_FILE
├── mcp
│   └── run [CONFIG_PATH]
├── schema
│   ├── publish
│   └── config
└── ci [--target TARGET]
    └── install
        ├── analyze
        └── publish
```
