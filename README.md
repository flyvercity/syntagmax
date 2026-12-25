# Syntagmax

[![PyPI](https://img.shields.io/pypi/v/syntagmax)](https://pypi.org/project/syntagmax/)
[![License](https://img.shields.io/pypi/l/syntagmax)](LICENSE)

**Git-native requirements management: keep requirements in Markdown, check traceability and change impact in CI.**

**Website:** [syntagmax.dev](https://syntagmax.dev/)

## Why Syntagmax

Requirements management tools are often expensive to buy and to support, carry far more features than a small team needs, and ask you to reshape your process around them. Syntagmax takes a different route: requirements are plain text files in your Git repository, next to the code they describe.

- **Plain files.** Requirements live in Markdown files, Obsidian notes or marked blocks in source code and tests. They are reviewed in pull requests like any other change.
- **Your own model.** A metamodel file declares artifact types, their attributes and how they trace to each other. `syntagmax analyze` checks every artifact against it.
- **Traceability.** Links from system requirements to software requirements, code and tests are verified, and `syntagmax trace` exports a trace matrix to CSV.
- **Change impact.** `syntagmax change report` compares two Git revisions and reports what changed in each group of artifacts.
- **Command line.** Everything runs as a CLI, locally or in a CI job.

## Quick Start

Install Syntagmax (Python 3.13 or newer is required) and write the demo project into a new, empty directory:

```bash
pip install syntagmax
mkdir demo
cd demo
syntagmax init --example
```

`init --example` refuses to write into a non-empty directory. The demo project contains system requirements (`SYS/`), software requirements (`REQ/`), code (`src/`) and tests (`tests/`). A software requirement looks like this:

```markdown
# REQ-002: Failsafe Handler

[REQ]
The flight computer software shall monitor the command link watchdog timer and trigger the failsafe state machine upon timeout, initiating return-to-home guidance mode.
[id] REQ-002
[parent] SYS-002
```

and the code that implements it points back to it:

```python
# [< id=SRC-002 parent=REQ-002 >>>
def handle_failsafe(event):
    if event == 'LINK_LOSS':
        trigger_rth()
# >]
```

Check the model and build a trace matrix:

```bash
syntagmax --render-tree analyze
syntagmax trace --child REQ --parent SYS
```

`analyze` writes `.syntagmax/outputs/report.md`, which starts with `No errors found.` and the artifact tree. `trace` writes a CSV file under `.syntagmax/outputs/trace/`:

```text
RecordNumber,ChildID,ParentID
1,REQ-001,SYS-001
2,REQ-002,SYS-002
3,REQ-003,SYS-003
4,REQ-004,SYS-003
5,REQ-005,
```

`REQ-005` has no parent: in the demo it is a derived requirement.

`change report` needs a Git repository with at least one commit:

```bash
git init
git add .
git commit -m "demo"
syntagmax change report --base HEAD --target working
```

It writes one report per artifact group under `.syntagmax/outputs/change/`. Edit a requirement, for example `REQ/REQ-002.md`, and run it again: the software requirements report lists the changed file and the modified artifact.

## Start Your Own Project

To initialize a new Syntagmax project in the current directory:

```bash
syntagmax init
```

This command creates a `.syntagmax` directory with:
- `config.toml`: A template configuration file with common options.
- `project.syntagmax`: A basic metamodel definition to get you started.

## Quick Demo (Development Environment)

The commands below are for a clone of this repository.


Run example analysis with:

```bash
uv run syntagmax --render-tree --cwd ./example/obsidian-driver/ analyze
```

Run example publishing with:

```bash
uv run syntagmax --cwd ./example/obsidian-driver publish .syntagmax/outputs/output.md
```

Run example tracing export with:

```bash
uv run syntagmax --cwd ./example/obsidian-driver trace --child REQ --parent SYS
```

## Configuration

Syntagmax uses a TOML configuration file (default `.syntagmax/config.toml`). Override the path with the global `-f` / `--config-file` option:

```bash
syntagmax -f path/to/config.toml analyze
```

Key sections include:

- `[[input]]` — input source definitions (driver, artifact type, filters)
- `output_path` — base directory for report-like outputs (relative to config file directory)
- `[publish]` — publish pipeline settings (config file path, cross-input duplicate validation)
- `[metrics]` — metrics collection settings
- `[impact]` — impact analysis settings
- `[metamodel]` — metamodel file path
- `[trace]` — trace export plugin configuration

For details on how all these paths are resolved relative to the project configuration file, see the [Paths Reference](docs/reference/paths.md).

```toml
base = ".."
log_level = "info"

[[input]]
name = "requirements"
dir = "requirements/REQS"
driver = "obsidian"

[metrics]
enabled = true

[metamodel]
filename = "project.syntagmax"
```

For the full schema, input source options, and marked fragments, see [docs/reference/configuration.md](docs/reference/configuration.md). Detailed path resolution rules are described in [docs/reference/paths.md](docs/reference/paths.md).

For detailed Obsidian driver extraction rules, block termination behavior, and fragment marker processing, see [docs/reference/obsidian.md](docs/reference/obsidian.md).

## Git Integration

Syntagmax automatically extracts revision history for each artifact using Git. This provides traceability and helps track changes over time.

### Revision Descriptors

Each artifact is attached with a set of revisions. A revision includes:
- **Short Hash**: The 7-character commit hash.
- **Timestamp**: Date and time of the commit.
- **Author**: Email of the commit author.

### Extraction Logic

- **Text-based artifacts** (e.g., source code sections, Obsidian requirements): Syntagmax uses `git blame` to identify all commits that affected the specific lines where the artifact is defined.
- **Sidecar artifacts**: Syntagmax identifies the last commit that affected the primary file (e.g., an image) and all commits that affected the sidecar metadata file.

### Disabling Git Integration

If you want to skip git history extraction (e.g., if you are not in a git repository or want to speed up analysis), use the `--no-git` flag:

```bash
syntagmax analyze --no-git
```

## Running Analysis

The `analyze` command is the primary way to process your project. It supports a dynamic execution pipeline where you can request a specific target step.

```bash
syntagmax analyze [STEP]
```

The command exits with code `1` when the report contains validation errors (and `0` otherwise), while configuration, usage, Git, plugin, or I/O failures exit with their own distinct exit codes (see [Error Behaviour and Exit Codes](docs/reference/exit-codes.md)), so CI pipelines can distinguish requirement findings from operational failures.

### Target Steps

Syntagmax will automatically resolve and execute all dependencies required for the requested step:

| Step | Description |
|------|-------------|
| `extract` | Only extract artifacts from source files. |
| `tree` | Build and validate the artifact tree. |
| `impact` | Perform impact analysis (requires git history). |
| `metrics` | (Default) Calculate project metrics and coverage. |

Example:
```bash
# Run impact analysis only
syntagmax analyze impact
```

## Report Output

All analysis outputs (errors, metrics, impact, and optionally the artifact tree) are combined into a single Markdown report file.

- **Default location:** `<output_path>/report.md` (default: `.syntagmax/outputs/report.md`)
- **Override with:** `--output <path>` or `--output console` to print to stdout
- **Tree inclusion:** Pass `--render-tree` to include the artifact tree in the report
- **Section order:** Errors (grouped by input → category) → Artifact Tree → Metrics (aggregate + per-input) → Impact Analysis → AI Analysis

Example:
```bash
# Generate report with tree to default location
syntagmax --render-tree analyze

# Print report to stdout
syntagmax --render-tree analyze --output console
```

### JSON Output

Add the global `--json` flag to get machine-readable JSON instead of Markdown (or CSV for `trace`) from `analyze`, `change report` and `trace`:

```bash
syntagmax --json analyze --output console
syntagmax --json change report --base HEAD~1 --target HEAD --output console
syntagmax --json trace --child REQ --parent SYS --output console
```

In JSON mode stdout carries only the JSON document; status messages go to stderr. JSON Schemas ship with the package. `publish` does not support `--json`. See [docs/reference/json-output.md](docs/reference/json-output.md).

### Report Configuration

Optional report formatting settings in `config.toml`:

```toml
[report]
path_as_links = true       # Render file paths as clickable links (default: false)
wiki_links = false          # Use [[wiki-link]] style for Obsidian (default: false)
```

- `path_as_links = false` (default): plain text paths in error messages
- `path_as_links = true, wiki_links = false`: standard Markdown links `[file.md](path/to/file.md#L10)`
- `path_as_links = true, wiki_links = true`: Obsidian wiki links `[[path/to/file.md]]`

File paths are relative to the project root. Standard Markdown links include line anchors (`#L<line>`) when available; wiki links do not (Obsidian limitation).

Standard Markdown links are percent-encoded for Obsidian compatibility — spaces become `%20`, Cyrillic and other non-ASCII characters are encoded, and special characters like parentheses are escaped.

### Error Grouping

Errors are grouped by input record name, then by error category:

```markdown
## Errors
Total errors: 151

### system-requirements
#### Attribute Errors (30)
1. Missing mandatory attribute: 'status'
...
#### Reference Errors (15)
...

### software-requirements
#### Schema Errors (20)
...
```

Errors not attributable to a specific input (e.g., structural issues) appear under a "Global" heading.

### Task Generation

Syntagmax can automatically generate task files from impact analysis results. Each outdated artifact (suspicious link) produces a dedicated markdown task file tracking the verification work.

Enable in `config.toml`:

```toml
[impact]
enabled = true
tasks_enabled = true
```

Alternatively, use the `--tasks` CLI flag to enable task generation without modifying the config file:

```bash
syntagmax analyze --tasks impact
```

Task files are written to `.syntagmax/tasks/` by default (since `tasks_dir` is resolved relative to the config file directory) and include full references to both parent and child artifacts with their revision information.

For the full configuration reference including custom templates, atype mapping, and de-duplication behavior, see [docs/reference/configuration.md](docs/reference/configuration.md).

## Metamodel DSL

Syntagmax allows defining a custom metamodel for artifacts and their attributes using a simple DSL. This metamodel is used for static validation of requirements and other artifacts.

**Companion VS Code Extension:** [syntagmax-vscode](https://github.com/flyvercity/syntagmax-vscode)

```model
artifact REQ:
    attribute id is mandatory string
    attribute contents is mandatory string
    attribute parent is optional reference to parent
    attribute status is mandatory enum [draft, active, retired]
    attribute verify is optional string
    attribute priority is mandatory integer

trace from REQ to SYS is mandatory via commit
```

For the full syntax reference, types, trace modes, multiple attributes, and impact analysis logic, see [docs/reference/metamodel.md](docs/reference/metamodel.md).

## Editing and Identification

Syntagmax provides a command to assign or update artifact IDs according to a schema. This is useful when you want to ensure a consistent naming convention across your project.

### Quick Editing Demo

```bash
mkdir tmp
cp -rf ./example/renumber-demo ./tmp/
uv run syntagmax --cwd ./tmp/renumber-demo edit identification --all
```

### Identification Command

To assign IDs to artifacts, use the `edit identification` command:

```bash
syntagmax edit identification --all
```

#### Options:
- `--all`: Process all artifacts.
- `--atype <type>`: Process only artifacts of a specific type.
- `--force`: Renumber all artifacts from 1, ignoring existing valid IDs.
- `--dry-run`: Show what changes would be made without actually modifying any files.

### ID Preservation

By default, `edit identification` preserves artifacts that already have valid IDs and only assigns new IDs where needed.

**When IDs are preserved:** Without `--force`, artifacts whose current ID matches the resolved schema (defined in the metamodel via `id is TYPE as SCHEMA`) are never modified. The schema is resolved per artifact type from the metamodel.

**When IDs are renumbered:** Only artifacts with absent, empty, or template IDs (containing literal `{num}` or `{atype}` macros) are renumbered. New IDs start from `max(existing valid numbers) + 1` for each artifact type.

**`--force` mode:** All artifacts are renumbered sequentially from 1, regardless of current ID validity.

**Padding semantics:** `{num:3}` means "at least 3 digits". `REQ-1234` is valid under schema `REQ-{num:3}`. Generated IDs are zero-padded to at least N digits but never truncated.

**Per-type isolation:** Each artifact type (e.g., `REQ`, `SYS`) is numbered independently with its own counter and max tracking.

**Example:**

Before (metamodel schema: `REQ-{num:3}`):
```
file-a.md: REQ-002, <undefined>, REQ-005
file-b.md: REQ-{num:3}, <undefined>
```

After `syntagmax edit identification --all`:
```
file-a.md: REQ-002, REQ-006, REQ-005
file-b.md: REQ-007, REQ-008
```

REQ-002 and REQ-005 are preserved (valid). New IDs start at 006 (max=5, next=6).

After `syntagmax edit identification --all --force`:
```
file-a.md: REQ-001, REQ-002, REQ-003
file-b.md: REQ-004, REQ-005
```

All artifacts renumbered from 1 in sort order.

### Bulk Attribute Manipulation

The `edit attrs` command adds, removes, or replaces attributes across all artifacts in an input section. Supported drivers are `obsidian` and `simple-markdown` (for `simple-markdown`, only `--type attr`, i.e. YAML frontmatter, is available; frontmatter comments, quoting, key order, line endings, and a UTF-8 BOM are preserved).

```bash
syntagmax edit attrs [OPTIONS]
```

#### Options:

| Option | Default | Description |
|--------|---------|-------------|
| `-o, --operation` | `add` | Operation: `add`, `del`, or `replace` |
| `-t, --type` | `attr` | Target: `attr` (YAML) or `field` (inline `[FIELD]`) |
| `-n, --name` | — | Attribute name. Omit for `add` to add all mandatory metamodel attributes. |
| `-l, --value` | `TBD` | Attribute value. Defaults to `TBD` for `add`. |
| `-s, --section` | — | Input record name (required) |
| `--csv` | — | CSV file for per-artifact value lookup |
| `--csv-id-column` | `id` | CSV column for artifact ID matching |
| `--csv-value-column` | `value` | CSV column for attribute value |
| `-d, --csv-delimiter` | `,` | CSV column delimiter |
| `--dry-run` | — | Preview changes without modifying files |

#### Examples (Development Environment):

```bash
# Add all missing mandatory attributes (from metamodel) with TBD
uv run syntagmax --cwd ./example/obsidian-driver edit attrs -s software-requirements --dry-run

# Add 'owner' attribute with TBD to all SYS requirements
uv run syntagmax --cwd ./example/obsidian-driver edit attrs -s system-requirements -n owner
```

#### Examples as a Tool

```bash
# Replace 'status' to 'active' across all REQ artifacts
syntagmax edit attrs -s requirements -o replace -n status -l active

# Remove 'verified' from all artifacts in a section
syntagmax edit attrs -s system-requirements -o del -n verified

# Import values from a CSV file (with --value as fallback for unmatched IDs)
syntagmax edit attrs -s requirements -o replace -n doors_id --csv mapping.csv --csv-id-column ext_id --csv-value-column doors_id -l UNKNOWN
```

#### Behavior Notes:

- **add**: Skips artifacts that already have the attribute. Uses `TBD` if no value given.
- **del**: Removes the attribute wherever it exists; no-op otherwise.
- **replace**: Updates existing values in-place (preserving field position); appends if missing.
- **Metamodel-driven add**: Omit `--name` to add all mandatory attributes defined in the metamodel.
- **CSV mapping**: `--csv` takes precedence; `--value` serves as fallback for unmatched IDs.
- **Atomic writes**: All changes are computed in memory before any file is written.

### Marker Renumbering

The `edit markers renumber` command assigns sequential numeric IDs to non-artifact marked text blocks (e.g., `[COM]`, `[NOTE]`) that don't already have explicit IDs.

```bash
syntagmax edit markers renumber --all
```

#### Options:
- `--all`: Renumber across all input records (required unless `--section` is used).
- `--section <name>`: Restrict to a specific input record.
- `--marker <name>`: Only renumber blocks of a specific marker type.
- `--dry-run`: Show what changes would be made without modifying files.

#### Behaviour:
- Numbering is independent per marker type (COM numbering does not affect NOTE).
- New IDs start from `max_existing + 1` (or 1 if no numeric IDs exist for that type).
- Original marker casing is preserved: `[com]` → `[com 3]`.
- All marker formats are supported: closed (`[COM]...[/COM]`), unclosed, and line-prefix.

#### Examples:

```bash
# Renumber all unmarked blocks
syntagmax edit markers renumber --all

# Preview changes
syntagmax edit markers renumber --all --dry-run

# Only renumber COM markers in system-requirements
syntagmax edit markers renumber --section system-requirements --marker COM
```

## Publishing

Syntagmax can combine project inputs into structured markdown documents, with optional DOCX/PDF export via Pandoc. Rendering is controlled by `publish.yaml` configuration.

```bash
# Publish all records to separate files
syntagmax publish --all

# Single consolidated document with DOCX export
syntagmax publish --all --single --docx --output ./reports/full-document.md
```

For the full command reference, `publish.yaml` schema, rendering configuration, and DOCX template options, see [docs/reference/publishing.md](docs/reference/publishing.md).

### Obsidian Attachment Folder Integration

If your Obsidian vault uses a configured attachment folder (set via Vault Settings → Files & Links → Attachment folder path), Syntagmax can read this setting to resolve image references during publishing.

Enable it in your `config.toml`:

```toml
[drivers.obsidian]
integration = true
```

This reads `.obsidian/app.json` from your project root to find `attachmentFolderPath`, and uses it as the primary lookup location for `![[image.png]]` references. Both vault-relative (e.g. `attachments/pics`) and note-relative (e.g. `./assets`) paths are supported.

For full details, see the [configuration reference](docs/reference/configuration.md#obsidian-driver-driversobsidian).

### Strict Line Breaks

Obsidian treats single newlines as visible line breaks by default, which differs from standard Markdown. The `strict_line_breaks` setting controls whether Syntagmax transforms single newlines into Markdown hard breaks (`  \n`) during extraction.

```toml
[drivers.obsidian]
strict_line_breaks = "off"      # Apply Obsidian-style relaxed line breaks
```

Set to `"auto"` to read the setting from your vault's `.obsidian/app.json` (requires `integration = true`):

```toml
[drivers.obsidian]
integration = true
strict_line_breaks = "auto"
```

For full details, see the [configuration reference](docs/reference/configuration.md#strict-line-breaks).

## Tracing Export

Syntagmax can export artifact traceability relationships as CSV or TSV matrices. The export uses left outer join semantics — every lead artifact appears even if it has no links to the target type.

```bash
syntagmax trace [OPTIONS]
```

### Options

| Option | Required | Default | Description |
|--------|----------|---------|-------------|
| `--child <type>` | Yes | — | Artifact type of the child (e.g., `REQ`) |
| `--parent <type>` | Yes | — | Artifact type of the parent (e.g., `SYS`) |
| `--forward` / `--reverse` | No | `--forward` | Direction: forward (child→parent) or reverse (parent→child) |
| `--attribute <name>` | No | — | Additional lead artifact attributes to include (repeatable) |
| `--flat` | No | — | Combine multiple linked IDs into semicolon-separated values |
| `--delimiter <char>` | No | `,` | Column delimiter (auto-detects `\t` for `.tsv` output) |
| `--output <path>` | No | `<output_path>/trace/trace-<child>-<parent>-<date>.csv` | Output path (use `console` for stdout) |

### Plugin-Based Export

Trace export can be delegated to plugins via the `[trace]` config section:

```toml
[trace]
plugins = ["tsv-export"]
```

When `trace.plugins` is non-empty, all listed plugins run sequentially — each receives the same trace matrix. When the list is empty (or the `[trace]` section is absent), the built-in CSV/TSV writer is used.

Each plugin listed must be declared in a `[[plugin]]` block and implement the `export_trace` hook. See [docs/reference/plugins.md](docs/reference/plugins.md) for the full plugin API.

### Forward vs Reverse

- **Forward** (default): Lead artifacts are children. Each row shows a child ID and its linked parent ID(s).
- **Reverse**: Lead artifacts are parents. Each row shows a parent ID and its linked child ID(s).

### Left Outer Join

All lead artifacts appear in the output even if they have no links to the target type. Unlinked artifacts have an empty linked ID column, making it easy to spot coverage gaps.

### Flat Mode

Without `--flat`, a child with multiple parents produces one row per link. With `--flat`, all linked IDs are combined into a single semicolon-separated cell.

### Examples

```bash
# Forward matrix (REQ → SYS) as CSV
syntagmax trace --child REQ --parent SYS

# Reverse matrix with attributes
syntagmax trace --child REQ --parent SYS --reverse --attribute title

# Flat mode, TSV output
syntagmax trace --child REQ --parent SYS --flat --output .syntagmax/outputs/trace.tsv

# Export to stdout
syntagmax trace --child REQ --parent SYS --output console
```

## Plugins

Syntagmax supports a plugin system that allows custom transformations during the publish pipeline. Plugins are distributed separately from the core project — either as local Python files or as installable packages.

Plugins are declared in `config.toml` via `[[plugin]]` blocks and can implement hooks for:

- **`transform_blocks`** — modify the block tree before rendering
- **`transform_markdown`** — transform rendered markdown before writing
- **`filter_block`** — per-block pre-publishing filter (activated via `--pre-filter`)
- **`export_trace`** — custom tracing export format (activated via `[trace] plugins` config)

```toml
[[plugin]]
name = "add-header"
source = "local"
enabled = true

[plugin.params]
title = "My Document"
```

For the full plugin API, configuration options, local/package plugin setup, and working examples, see [docs/reference/plugins.md](docs/reference/plugins.md).

## Change Reports

Syntagmax can generate change reports comparing artifacts between two Git revisions. Reports analyze changes at the artifact level (added, modified, removed requirements) with field-level detail.

### Basic Usage

```bash
# Compare last commit against current HEAD
syntagmax change report --base HEAD~1 --target HEAD

# Compare two tags
syntagmax change report --base v1.2.0 --target v1.3.0

# Compare branches
syntagmax change report --base release --target develop
```

### Options

| Option | Default | Description |
|--------|---------|-------------|
| `--base` | (required) | Base Git revision (commit, tag, branch, HEAD, HEAD~N) |
| `--target` | (required) | Target Git revision |
| `--output` | `.syntagmax/outputs/change/` | Output directory or `console` for stdout |
| `--include-non-artifact` | off | Include non-artifact text block changes |
| `--single` | off | Generate a single consolidated report |
| `--summary` | off | Generate abbreviated summary report (no content) |

### Supported Revisions

- Commit hash (full or short)
- Tag name
- Branch name
- `HEAD`, `HEAD~N`
- `working` — compare against uncommitted changes in the working directory

### Output

Reports are generated per input record with filenames:
```
<section>-<base_rev>-to-<target_rev>-<YYYYMMDD>.md
```

Use `--single` to generate one consolidated report across all records.
Use `--output console` to print to stdout.
Use `--summary` to generate an abbreviated report showing only file paths, changed object IDs, and text fragment locations — no content or attribute diffs are included. Summary reports use the filename suffix `-summary` (e.g. `<section>-...-summary.md`).

```bash
# Quick overview of changes between tags
syntagmax change report --summary --base v1.2.0 --target v1.3.0
```

### Prerequisites

- Git version >= 2.5 (required for worktree support)
- `.syntagmax/worktrees/` must be listed in `.gitignore`

### Example Report Structure

```
# Change Report
## Repository Information
## Summary
## Changed Files (table: Filename | Status | Objects changed)
## Detailed Changes
### Artifacts (grouped by file)
### Text fragments (grouped by file)
### Binary Artifacts (grouped by file)
### Extraction Errors
```

The report includes:
- Summary statistics (files changed, artifacts added/modified/removed)
- Changed files as a table listing affected object IDs and their statuses
- For each modified artifact: text changes rendered as blockquoted markdown and attribute change tables
- For sidecar-managed binary artifacts (images, diagrams): SHA-256 hash comparison, file size, and pixel dimensions (requires optional `Pillow` dependency)
- Fallback plain-text diffs when artifact extraction fails

### Baselining

The `change baseline` command creates a consistent annotated git tag across all repositories that input records point to. This is useful for marking baseline snapshots in multi-repo requirement projects.

```bash
# Create a baseline tag
syntagmax change baseline v1.0.0

# With a custom annotation message
syntagmax change baseline v1.0.0 -m "Release 1.0.0 baseline"

# Preview without creating tags
syntagmax change baseline v1.0.0 --dry-run

# Overwrite existing tags
syntagmax change baseline v1.0.0 --force
```

#### Options

| Option | Default | Description |
|--------|---------|-------------|
| `-m, --message` | `Baseline created by Syntagmax` | Tag annotation message |
| `--force` | off | Overwrite existing tags |
| `--dry-run` | off | Preview actions without creating tags |

#### Behaviour

- Discovers all distinct git repositories from input records
- Refuses to proceed if any repo has uncommitted or untracked changes
- Creates annotated tags at HEAD in each repo
- Validates tag name against optional `tag_pattern` regex (see [configuration](docs/reference/configuration.md#baseline-baseline))
- Atomic: if tagging fails in any repo, already-created tags are rolled back
- Prints a push reminder after successful tagging

#### Configuration

Optionally restrict tag names with a regex pattern in `config.toml`:

```toml
[baseline]
tag_pattern = "^v\\d+\\.\\d+\\.\\d+$"
```

## Localization

Syntagmax supports localized report output.

### Configuration

Set the output language in your `config.toml`:

```toml
language = "code"
```

Or use the global CLI flag (overrides the config file):

```bash
syntagmax --lang ru analyze
syntagmax --lang ru change report --base HEAD~1 --target HEAD
```

### Resolution Order

1. CLI `--lang` flag (highest priority)
2. Project `config.toml` `language` field
3. Global `~/.config/syntagmax/config.toml` `language` field
4. Default: `en`

### Scope

Localization applies to:
- Analysis reports (metrics, impact, errors)
- Change reports (full and summary)

It does **not** apply to:
- `publish` command output (renders user content as-is)
- MCP server responses (remain English for LLM compatibility)

## Log Level Control

Syntagmax provides a unified `--log` CLI option to control console log verbosity.

### Available Levels

| Level | Description |
|-------|-------------|
| `debug` | Verbose output including internal diagnostics |
| `info` | Standard operational messages (default) |
| `warning` | Warnings and errors only |
| `error` | Errors only |
| `silent` | Suppress all console output |

### Usage

```bash
# Run with debug logging
syntagmax --log debug analyze

# Suppress warnings
syntagmax --log error analyze

# Treat warnings as fatal errors
syntagmax --warnings-as-errors analyze
```

### Configuration

Log level and warnings behaviour can be set in `config.toml`:

```toml
log_level = "info"
warnings_as_errors = false
```

### Resolution Order

1. CLI `--log` flag (highest priority)
2. Project `config.toml` `log_level` field
3. Global config `log_level` field
4. Default: `info`

### Global Configuration

The global configuration file is located at:
- `$SYNTAGMAX_HOME/config.toml` (if `SYNTAGMAX_HOME` is set)
- `~/.config/syntagmax/config.toml` (default)

Set `SYNTAGMAX_HOME` to override the default global configuration directory.

## Error Behaviour and Exit Codes

Syntagmax uses distinct numerical exit codes for each non-successful failure class so CI workflows, scripts, and tooling wrappers can reliably distinguish domain validation errors from CLI usage, configuration, Git, plugin, or external tool failures:

| Code | Class | Summary |
|-----:|-------|---------|
| `0` | `OK` | Success |
| `1` | `VALIDATION_ERROR` | Artifact, extraction, schema, or traceability validation errors |
| `2` | `USAGE_ERROR` | Invalid CLI syntax, option value, or flag combination |
| `65` | `DATA_ERROR` | Malformed runtime input data (CSV, impact task) or directory precondition failure |
| `66` | `GIT_ERROR` | Git repository, worktree, revision, or baseline tagging failure |
| `69` | `EXTERNAL_TOOL_ERROR` | External tool (`pandoc` or AI agent) missing, timed out, or failed |
| `70` | `INTERNAL_ERROR` | Internal software error or incomplete installation |
| `74` | `IO_ERROR` | Filesystem read/write or permission error |
| `76` | `PLUGIN_ERROR` | Plugin discovery, loading, or hook contract/execution failure |
| `77` | `WARNINGS_ERROR` | Warnings promoted to fatal error (`--warnings-as-errors`) |
| `78` | `CONFIG_ERROR` | Configuration, metamodel, publish config, or target section/driver error |
| `130` | `INTERRUPTED` | Interrupted by user (`Ctrl+C` / `SIGINT`) |

For full details, command-by-command exit code matrices, precedence rules, `--json` / `--log silent` stream behaviour, and CI scripting examples, see [docs/reference/exit-codes.md](docs/reference/exit-codes.md).

## AI Commands

Syntagmax integrates with local CLI AI coding agents to automate verification tasks. All AI commands are grouped under `syntagmax ai`.

> ⚠️ **Unrestricted Agent Execution:** Syntagmax invokes AI agents with full file system and shell access — the same permissions as the current user. The agent is NOT sandboxed. Always review changes with `git diff` before committing.

### Verify Impact Task

Use an AI agent to verify whether an impact task has been addressed:

```bash
syntagmax ai verify .syntagmax/tasks/TASK-IMPACT-REQ-003-SYS-003.md
```

The agent reads the parent and child artifacts, assesses consistency, and updates the task file with a verification report. The prompt includes explicit repository root paths and file paths relative to those roots, enabling the agent to locate artifacts immediately without searching. The report contains the following sections:

- **Parent Changes** — summarises what changed in the parent artifact since the link was established.
- **Child Changes** — summarises what changed in the child artifact.
- **Change Mapping** — maps each parent change to the corresponding child update (or notes gaps).
- **Rationale** — the agent's overall assessment of whether the child still satisfies the parent.

For the full report format, see [docs/reference/ai.md](docs/reference/ai.md).

#### Options

| Option | Default | Description |
|--------|---------|-------------|
| `--agent <name>` | Config default (`kiro`) | Override the default agent |

#### Configuration

```toml
[ai]
agent = "kiro"
persona = "You are a systems engineer reviewing requirements traceability."
```

#### Supported Agents

Kiro CLI, Claude Code, Codex, Copilot, OpenCode, Antigravity, and Mistral Vibe are supported out of the box. Custom agents can be added via a YAML registry file. Agents that require a `.cmd` or `.ps1` wrapper on Windows are resolved automatically via `shutil.which()` (see [docs/reference/ai.md](docs/reference/ai.md#windows-support)).

For the full AI commands reference, agent registry format, and prompt customisation, see [docs/reference/ai.md](docs/reference/ai.md).

## MCP Server

Syntagmax includes a Model Context Protocol (MCP) server that allows LLMs to interact with your requirements directly.

### Tools

- `list_artifacts`: Returns a list of all artifacts in the system.
- `search_artifacts`: Search for requirements by keyword.
- `get_artifact_content`: Fetch full details of a specific requirement (including traceability).

### Running the Server

To start the server using Server-Sent Events (SSE):

```bash
syntagmax mcp run --transport sse --port 8000
```

### Sample Configuration

To use Syntagmax with an MCP client that supports SSE, point it to the server's endpoint:

```json
{
  "mcpServers": {
    "syntagmax": {
      "url": "http://127.0.0.1:8000/sse"
    }
  }
}
```

Note: When running via SSE, the server must be started manually or managed by a process manager before the client connects.


## Embedding Syntagmax as a library

Beyond the CLI, Syntagmax can be embedded directly as a Python library through the `syntagmax.api` facade. A host application (for example, a web GUI running the core in-process) opens a project, reads structured artifact views, runs analysis, and performs writes — while delegating all domain logic back to the core. The CLI continues to work unchanged.

```python
from syntagmax import api

# Open a project by pointing at its config.toml. Options mirror the CLI defaults.
session = api.open_project(
    'example/obsidian-driver/.syntagmax/config.toml',
    options=api.Options(no_git=True),
)

# Read structured views (not formatted strings).
for view in session.query(atype='REQ'):
    print(view.aid, view.fields.get('title'))

req = session.get('REQ-001')
if req is not None:
    print(req.aid, req.atype, req.parents, req.children)

# Search: case-insensitive, AND semantics across aid, atype, and all fields
# (including the body contents).
hits = session.search('non-blocking serializes')

# Analyse: structured diagnostics plus pass-through metrics and impact.
result = session.analyse()
for diag in result.diagnostics:
    print(diag.severity, diag.category, diag.location, diag.message)

# Write (obsidian driver only in this phase): edit returns the updated view.
updated = session.edit('REQ-001', fields={'status': 'retired'})
print(updated.fields.get('status'))
```

`open_project` returns a synchronous, thread-safe `Session`. Reads return structured `ArtifactView` dataclasses, `analyse()` returns structured `Diagnostic` objects, and the write seam (`edit`/`create`/`delete`) currently supports only the obsidian driver — call `session.capabilities(driver)` to discover what a driver supports. Writes mutate files on disk but never commit; Git remains the host's responsibility.

`session.metamodel()` returns the project metamodel (artifact types, attributes, value types, mandatory flags, enum values, trace parents) as a JSON-serializable dictionary, so form builders and other clients do not need to parse `project.syntagmax`. For the `obsidian` and `text` drivers, each `ArtifactView` also carries a `location` with the source file and inclusive line range of the artifact.

For the full facade reference — `Options`, every `Session` method, `ArtifactView`, `Diagnostic`, `AnalysisResult`, the per-driver capability model, thread-safety, the `reload()` trade-off, and the `ReportError → Diagnostic` mapping — see [docs/reference/embedding-api.md](docs/reference/embedding-api.md).
