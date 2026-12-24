# Configuration Reference

Syntagmax uses a TOML configuration file (default `.syntagmax/config.toml`).

For a detailed explanation of how Syntagmax handles different directories, relative path resolution, and editor integration (e.g., Obsidian), see the [Paths Reference](paths.md).

## Top-level Options

| Option | Required | Description |
|--------|----------|-------------|
| `base` | Yes | Base directory path (relative to the config file). |
| `output_path` | No | Base directory for report-like outputs (relative to config file directory). Default: `outputs/`. |
| `log_level` | No | Console log verbosity: `debug`, `info`, `warning`, `error`, `silent`. Default: `info`. Can be overridden by `--log` CLI flag. |
| `warnings_as_errors` | No | Treat warnings as fatal errors. Default: `false`. Can be overridden by `--warnings-as-errors` CLI flag. |
| `language` | No | Output language for reports (`en` or `ru`). Default: `en`. Can be overridden by `--lang` CLI flag. |
| `publish` | No | Publish pipeline configuration. Accepts a string (path to publish config file) for backward compatibility, or a `[publish]` table with options. See [Publish Section](#publish-publish). |
| `input` | Yes | List of input source definitions |
| `drivers` | No | Driver-specific global defaults |
| `metrics` | No | Metrics collection settings |
| `metamodel` | No | Metamodel configuration |
| `report` | No | Report formatting settings (link styles) |
| `baseline` | No | Baseline tagging settings (tag name pattern) |
| `ai` | No | AI CLI agent settings for verification tasks. See [AI Reference](ai.md). |

## Input Sources (`[[input]]`)

Each input defines a source of requirements or artifacts:

| Field | Required | Default | Description |
|-------|----------|---------|-------------|
| `name` | Yes | — | Input source name |
| `dir` | Yes | — | Subdirectory relative to base directory |
| `driver` | Yes | — | Driver type: `obsidian`, `ipynb`, `markdown`, `simple-markdown`, etc. |
| `filter` | No | Driver-specific | File filter pattern (glob). Defaults: `obsidian` → `**/*.md`, `ipynb` → `**/*.ipynb`, `markdown` → `**/*.md`, `simple-markdown` → `**/*.md` |
| `atype` | No | `REQ` | Default artifact type for this source |
| `marker` | No | *atype* | Custom marker for artifacts (e.g., `[SYS]` in Markdown). Defaults to `atype`. |
| `markers` | No | `[]` | List of fragment markers for non-artifact text blocks (e.g., `["COM", "NOTE"]`). Obsidian driver only. |
| `publish` | No | — | Path to a per-record publish configuration file (relative to the base directory). If the file is not found, Syntagmax raises an error. See [Publishing Reference](publishing.md). |
| `task_template` | No | — | Per-record task template path (relative to base directory). Overrides global `tasks_template`. |
| `exclude_elements` | No | `[]` | Markdown elements to exclude at extraction time. Each entry is an object with `name` and optional `mode`. Merged with global `[drivers.obsidian]` defaults. See [Element Exclusion](#element-exclusion) below. |

## Marked Fragments (Obsidian Driver)

The `markers` option allows tagging non-artifact text blocks with named markers such as `[COM]...[/COM]` or `[NOTE]...[/NOTE]`. These marked fragments are extracted as `TextBlock`s with a `marker` field set, which can later influence publication filtering.

**Rules:**
- Markers are case-insensitive (`[com]...[/COM]` is valid)
- Marker values are stored in uppercase (e.g., `COM`, `NOTE`)
- Fragment markers must not collide with the artifact marker (fatal config error)
- No nesting or overlap between markers
- Only supported for the `obsidian` driver

**Example config:**

```toml
[[input]]
name = "system-requirements"
dir = "SYS"
driver = "obsidian"
markers = ["COM", "NOTE"]
```

**Example markdown:**

```text
This is a preamble. [COM]This is a comment.[/COM]
[note]This is a note.[/note]
Some more text.
[SYS]
Requirement body
[id] SYS-001
[/SYS]
```

This produces the following blocks:
- Regular text: `This is a preamble. `
- Comment fragment (marker=`COM`): `This is a comment.`
- Regular text: `\nSome more text.\n`
- Note fragment (marker=`NOTE`): `This is a note.`
- Artifact: `SYS-001`

For detailed syntax, marker formats, ID rules, and automatic ID assignment, see the [Obsidian driver reference](obsidian.md#fragment-markers).

## Drivers (`[drivers]`)

Global defaults for driver-specific behaviour. Per-record settings are merged with (not override) these defaults.

### Obsidian Driver (`[drivers.obsidian]`)

| Field | Required | Default | Description |
|-------|----------|---------|-------------|
| `exclude_elements` | No | `[]` | Markdown elements to exclude from text blocks at extraction time. Each entry is an object with `name` and optional `mode`. See [Element Exclusion](#element-exclusion) below. |
| `integration` | No | `false` | Enable reading Obsidian vault settings (e.g. `attachmentFolderPath`, `strictLineBreaks` from `.obsidian/app.json`). |
| `root` | No | `<base_dir>/.obsidian` | Override path to the `.obsidian` directory (relative to base dir). |
| `strict_line_breaks` | No | `"on"` | Line break handling mode. See [Strict Line Breaks](#strict-line-breaks) below. |

#### Obsidian Vault Integration

When `integration = true`, Syntagmax reads the Obsidian vault settings file (`.obsidian/app.json`) to discover the configured `attachmentFolderPath`. During publishing, image references (`![[image.png]]`) are resolved against this folder before falling back to the vault-wide file scan.

**Path resolution rules:**
- Vault-relative paths (e.g. `"attachments/pics"`) are resolved relative to the project base directory.
- Note-relative paths (e.g. `"./attachments"` or `"."`) are resolved relative to the current source note's directory.

If `.obsidian/app.json` is missing, unreadable, or does not contain `attachmentFolderPath`, a warning is logged and publishing falls back to the standard vault-wide image scan.

**Example:**

```toml
[drivers.obsidian]
integration = true
root = ".obsidian"  # optional, this is the default
```

#### Strict Line Breaks

Controls how single newlines in Obsidian Markdown source content are treated during extraction.

Obsidian by default treats a single newline as a visible line break (`<br>`). This is non-standard Markdown behavior — the Markdown spec treats single newlines as whitespace. The `strict_line_breaks` setting allows Syntagmax to match whichever behavior the user's vault is configured for.

**Accepted values:**

| Value | Meaning |
|-------|---------|
| `"on"` / `"true"` / `true` | Strict mode (standard Markdown). Single newlines are whitespace. No transformation applied. **(default)** |
| `"off"` / `"false"` / `false` | Obsidian relaxed mode. Single newlines become hard breaks (`  \n`) during extraction. |
| `"auto"` | Read the `strictLineBreaks` setting from Obsidian's `.obsidian/app.json`. Requires `integration = true`. |

When strict mode is OFF, the transformation converts single newlines to Markdown hard breaks (two trailing spaces + newline) at extraction time. This ensures that published output and Pandoc exports preserve the author's intended line breaks.

**Transformation rules:**
- Lines inside fenced code blocks are never modified.
- Empty/whitespace-only lines (paragraph separators) are never modified.
- Lines preceding a paragraph separator are never modified.
- Markdown block-level elements (headings, tables, lists, thematic breaks, HTML blocks) are never modified.
- Already-existing hard breaks (trailing `  ` or `\`) are not doubled.
- CRLF line endings are preserved.

**Note:** Syntagmax defaults to `"on"` (standard Markdown) while Obsidian itself defaults to relaxed breaks. Users wanting vault-consistent behavior should use `"auto"` (with `integration = true`) or `"off"`.

**Example:**

```toml
[drivers.obsidian]
strict_line_breaks = "off"
```

Or using `auto` mode with vault integration:

```toml
[drivers.obsidian]
integration = true
strict_line_breaks = "auto"
```

**Error:** Setting `strict_line_breaks = "auto"` without `integration = true` is a fatal configuration error.

#### Element Exclusion

Each entry in `exclude_elements` is an object with two fields:

| Field | Required | Default | Description |
|-------|----------|---------|-------------|
| `name` | Yes | — | Element to exclude: `callouts`, `headings`, `horizontal_rules`, `frontmatter`, `tags` |
| `mode` | No | `string-on-start` | Removal mode: `only`, `string`, or `string-on-start` |

**Removal modes:**

| Mode | Behaviour |
|------|-----------|
| `only` | Remove the element marker/prefix but keep surrounding text on the line |
| `string` | Remove the entire line if the element is present anywhere |
| `string-on-start` | Remove the entire line if the element is the first non-whitespace |

**Mode semantics by element:**

| Element | `only` | `string` | `string-on-start` (default) |
|---------|--------|----------|----------------------------|
| `callouts` | Strip `> ` prefix, keep text (preserve indentation) | Remove line | Remove line |
| `headings` | Strip `# ` prefix, keep text (preserve indentation) | Remove line | Remove line |
| `horizontal_rules` | Remove line | Remove line | Remove line |
| `frontmatter` | Remove block | Remove block | Remove block |
| `tags` | Strip `#tag` inline, keep surrounding text | Remove entire line if any tag present | Remove line if tag starts it; strip inline otherwise |

For `frontmatter` and `horizontal_rules`, all three modes behave identically (complete removal).

Filtering is code-block-aware: lines inside fenced code blocks (` ``` `) are never modified. Tags inside inline code spans (`` `#tag` ``) are also protected.

**Example:**

```toml
[drivers.obsidian]
exclude_elements = [
    {name = "frontmatter"},
    {name = "callouts", mode = "only"},
    {name = "tags", mode = "string-on-start"},
]
```

Per-record `exclude_elements` are merged (union) with the global list. Per-record mode takes precedence for the same element name:

```toml
[drivers.obsidian]
exclude_elements = [{name = "frontmatter"}, {name = "tags", mode = "only"}]

[[input]]
name = "system-requirements"
dir = "SYS"
driver = "obsidian"
exclude_elements = [{name = "callouts"}, {name = "tags", mode = "string"}]
# resolved: frontmatter (string-on-start), callouts (string-on-start), tags (string)
```

**Tags example:**

With `mode = "string-on-start"`, lines starting with a tag are removed entirely, while mid-line tags are stripped inline:

```toml
[drivers.obsidian]
exclude_elements = [{name = "tags", mode = "string-on-start"}]
```

Given source text:
```text
#internal remove this entire line
This requirement relates to safety. #safety #performance/telemetry

See `#example` in the code.
```

The extracted text block will contain:
```text
This requirement relates to safety.

See `#example` in the code.
```

Tags inside inline code, fenced code blocks, and URL anchors are never stripped.

## Simple Markdown Driver

The `simple-markdown` driver implements a one-file-one-artifact model. Each Markdown file in the input directory produces exactly one artifact.

### Extraction Rules

- **Frontmatter as attributes**: All top-level keys in the YAML frontmatter become artifact attributes. The frontmatter is delimited by `---` fences at the start of the file.
- **Implicit ID from filename**: If no `id` key is present in the frontmatter, the artifact ID is derived from the filename (stem without extension). For example, `TASK-002.md` yields ID `TASK-002`.
- **Body as contents**: Everything after the frontmatter is stored as the `contents` attribute.
- **Case-insensitive key handling**: The `id` and `atype` keys are matched case-insensitively and consumed (not passed through as regular attributes).

### Error Behaviour

| Condition | Result |
|-----------|--------|
| No frontmatter (no `---` fences) | Best-effort extraction: entire file body becomes `contents`, ID derived from filename |
| Malformed YAML in frontmatter | Extraction error reported for the file |
| Empty file | Skipped silently |
| Non-breaking space (NBSP, U+00A0) in the frontmatter | Extraction error reported for the file (also when the NBSP breaks the YAML syntax) |
| Non-breaking space (NBSP) in the body | Warning; the artifact is still extracted. `--warnings-as-errors` turns it into an error |

### Editing

The `simple-markdown` driver supports `edit attrs` (`--type attr` only) and `edit identification`. IDs and attributes are written to the YAML frontmatter, files are never renamed, and an artifact whose ID came from the filename gets an `id` key when it is renumbered. `edit markers` is not applicable to this driver.

### Example Configuration

```toml
[[input]]
name = "tasks"
dir = "tasks"
driver = "simple-markdown"
atype = "TASK"
```

### Example Markdown File

```markdown
---
id: TASK-001
status: open
priority: high
---
# Implement login page

The login page should support OAuth2 and email/password authentication.
```

This produces an artifact with:
- `id`: `TASK-001`
- `status`: `open`
- `priority`: `high`
- `contents`: `# Implement login page\n\nThe login page should support OAuth2 and email/password authentication.\n`

## Metrics (`[metrics]`)

| Field | Required | Default | Description |
|-------|----------|---------|-------------|
| `enabled` | No | `false` | Enable metrics collection |
| `requirement_type` | No | `REQ` | Requirement type to include |
| `status_field` | No | `status` | Status attribute name |
| `verify_field` | No | `verify` | Verify attribute name |
| `tbd_marker` | No | `TBD` | TBD detection marker |

## Impact Analysis (`[impact]`)

Impact analysis helps identify potentially outdated artifacts by comparing their parent revisions.

| Field | Required | Default | Description |
|-------|----------|---------|-------------|
| `enabled` | No | `false` | Enable impact analysis |

### Task Generation (`[impact]` task settings)

When impact analysis identifies outdated artifacts (suspicious links), Syntagmax can automatically generate task files to track the verification work.

| Option | Default | Description |
|--------|---------|-------------|
| `tasks_enabled` | `false` | Enable automatic task file generation from impact analysis |
| `tasks_dir` | `tasks/` | Directory for generated task files (relative to config file directory) |
| `task_dir` | — | Override directory for generated task files. Absolute paths are honoured as-is; relative paths resolve against the config file directory. When unset, `tasks_dir` behaviour applies. |
| `tasks_template` | — | Path to custom Jinja2 task template (relative to config file directory) |
| `task_atype_map` | `{}` | Mapping of `"parent_atype/child_atype"` to task artifact type. Fallback: `TASK` |

#### Task Directory Resolution (`task_dir`)

`task_dir` lets an embedding host redirect generated impact tasks out of the versioned worktree without changing default behaviour. It is resolved as follows:

- When `task_dir` is **set** and **absolute**, it is honoured as-is (tasks are written at that absolute path, which may lie outside the project root).
- When `task_dir` is **set** and **relative**, it resolves against the config file directory (the root directory).
- When `task_dir` is **unset** (the default), generation falls back to exactly the current `tasks_dir` behaviour: `<root>/<tasks_dir>`.

This mirrors the absolute-vs-relative handling of `output_path`. Default CLI behaviour is unchanged.

> **CLI override:** The `--tasks` flag on the `analyze` command forces `tasks_enabled = true` regardless of the config file setting. See [CLI Reference](CLI.md#analyze).

Per-input-record override:

| Option | Default | Description |
|--------|---------|-------------|
| `task_template` | — | Per-record task template path (relative to base directory). Overrides global `tasks_template`. |

#### Template Resolution Order

1. Per-input record `task_template` (resolved relative to `base_dir`) — highest priority
2. Global `tasks_template` in `[impact]` (resolved relative to config file directory) — fallback
3. Built-in `task.j2` from package resources — final fallback

This mirrors the `publish` config resolution pattern.

#### Task File Format

Task files use flat YAML frontmatter (no `attrs:` nesting) designed for a future `simple-markdown` driver. They must not be parsed using the `obsidian` driver.

```toml
[impact]
enabled = true
tasks_enabled = true
tasks_dir = "tasks/"
tasks_template = "custom-task.j2"

[impact.task_atype_map]
"SYS/REQ" = "TASK"
```

#### De-duplication

Task generation is revision-aware. Each task file stores `parent_revision` and `child_revision` hashes in its frontmatter. A task is regenerated only when the parent or child revision changes. If revisions match the current state, the task is skipped regardless of its status.

#### Filename Sanitization

Task filenames are derived from task IDs (`TASK-IMPACT-{child_aid}-{parent_aid}.md`). Characters `/`, `\`, `:`, `*`, `?`, `"`, `<`, `>`, `|` are replaced with hyphens.

## Output Path (`output_path`)

Controls the base directory for all report-like outputs: analysis reports, change reports, trace exports, and published documents.

| Field | Required | Default | Description |
|-------|----------|---------|-------------|
| `output_path` | No | `outputs/` | Base directory for generated outputs. Resolved relative to the config file directory. |

### Resolution

- Relative paths are resolved relative to the config file directory (e.g., `.syntagmax/`).
- Absolute paths are used as-is.
- Each command appends its own suffix: `report.md` (analyze), `change/` (change report), `trace-*.csv` (trace), etc.
- CLI `--output` on each subcommand takes precedence over the configured `output_path`.
- Does NOT affect `impact.tasks_dir` (tasks directory is configured independently).

### Example

```toml
# Default: outputs live in .syntagmax/outputs/
output_path = "outputs/"

# Custom: outputs live in a top-level reports/ directory
output_path = "../reports"
```

## Publish (`[publish]`)

Controls the publish pipeline configuration.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `config` | string | — | Path to publish config file (relative to config file directory). See [Publishing Reference](publishing.md). |
| `cross_input_duplicates` | bool | `true` | When `true`, block ID uniqueness is validated across all inputs globally. When `false`, duplicate block IDs are only flagged within the same input record. |

### Backward Compatibility

For backward compatibility, `publish` can still be specified as a plain string:

```toml
# Legacy form (equivalent to [publish] config = "publish.yaml")
publish = "publish.yaml"
```

### Example

```toml
[publish]
config = "publish.yaml"
cross_input_duplicates = false   # allow same block IDs across different inputs
```

### Use Case

When multiple input records use independent marker numbering schemes (e.g., `[COM 1]` in both `system-requirements` and `software-requirements`), the cross-input duplicate check produces false-positive errors. Set `cross_input_duplicates = false` to scope the check per-input.

## Report (`[report]`)

Optional section controlling analysis report formatting.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `path_as_links` | bool | `false` | Render file paths in error messages as clickable Markdown links |
| `wiki_links` | bool | `false` | Use `[[wiki-link]]` style instead of `[text](url)`. Only relevant when `path_as_links = true`. |

### Link Styles

- **Disabled** (`path_as_links = false`): Plain text paths in parentheses (default, backward compatible)
- **Markdown links** (`path_as_links = true, wiki_links = false`): `[filename.md](path/to/filename.md#L10)` — compatible with VS Code, GitHub, most Markdown viewers
- **Wiki links** (`path_as_links = true, wiki_links = true`): `[[path/to/filename.md]]` — compatible with Obsidian

### Path Resolution

All file paths in links are relative to the project root (working directory). This ensures links navigate correctly from the report file location.

Standard Markdown links are percent-encoded for Obsidian compatibility — spaces become `%20`, Cyrillic and other non-ASCII characters are URL-encoded, and special characters like parentheses are escaped. Wiki links are not encoded (Obsidian handles raw paths natively).

### Example

```toml
[report]
path_as_links = true
wiki_links = false
```

With this configuration, an error like:
```
Missing mandatory attribute: 'status' (REQ:REQ-001 in [requirements.md](REQ/requirements.md#L42))
```

## Metamodel (`[metamodel]`)

| Field | Required | Default | Description |
|-------|----------|---------|-------------|
| `filename` | No | — | Path to the `.syntagmax` file defining the project's metamodel. |

## Localization (`language`)

Controls the output language for generated reports (analysis reports and change reports).

| Field | Required | Default | Description |
|-------|----------|---------|-------------|
| `language` | No | `en` | Output language code. |

The language can also be set via the `--lang` CLI flag, which takes precedence over the config file value:

```bash
syntagmax --lang ru analyze
```

**Resolution order:**
1. CLI `--lang` flag
2. Project `config.toml` `language` field
3. Global `~/.config/syntagmax/config.toml` `language` field
4. Default: `en`

**Scope:** Localization applies to analysis reports and change reports only. The `publish` command and MCP server are not affected.

## Log Level (`log_level`, `warnings_as_errors`)

Controls console log verbosity and warning behaviour.

| Field | Required | Default | Description |
|-------|----------|---------|-------------|
| `log_level` | No | `info` | Console log verbosity. Accepted values: `debug`, `info`, `warning`, `error`, `silent`. Case-insensitive. |
| `warnings_as_errors` | No | `false` | When `true`, any warning emitted during an otherwise error-free run causes exit code `77` (`WARNINGS_ERROR`; see [Exit Codes Reference](exit-codes.md)). |

The log level can also be set via the `--log` CLI flag, which takes precedence over the config file value:

```bash
syntagmax --log debug analyze
syntagmax --warnings-as-errors analyze
```

**Resolution order:**
1. CLI `--log` flag (highest priority)
2. Project `config.toml` `log_level` field
3. Global config `log_level` field
4. Default: `info`

The same resolution order applies to `warnings_as_errors` (CLI flag > project config > global config > default `false`).

### Global Configuration

The global configuration file is located at:
- `$SYNTAGMAX_HOME/config.toml` (if the `SYNTAGMAX_HOME` environment variable is set)
- `~/.config/syntagmax/config.toml` (default)

Set `SYNTAGMAX_HOME` to override the default global configuration directory. This applies to all global settings (log level, language, etc.).

### Example

```toml
log_level = "warning"
warnings_as_errors = true
```

## Trace Export (`[trace]`)

Configuration for the `trace` command's plugin-based export.

| Field | Required | Default | Description |
|-------|----------|---------|-------------|
| `plugins` | No | `[]` | List of plugin names to run for trace export. Each name must match a `[[plugin]]` block. |

When `plugins` is non-empty, all listed plugins run sequentially — each receives the same trace matrix. When the list is empty (or the `[trace]` section is absent), the built-in CSV/TSV writer is used.

### Example

```toml
[[plugin]]
name = "tsv-export"
source = "local"

[plugin.params]
output = ".syntagmax/outputs/trace.tsv"

[trace]
plugins = ["tsv-export"]
```

Each plugin listed must implement the `export_trace` hook. See the [Plugins Reference](plugins.md) for the full API, including the `TraceMatrix` data model available to plugins.

## Baseline (`[baseline]`)

Optional configuration for the `change baseline` command which creates annotated git tags across all repositories that input records point to.

| Field | Required | Default | Description |
|-------|----------|---------|-------------|
| `tag_pattern` | No | — | Regex pattern that tag names must match. If set, `change baseline` rejects tag names that do not fully match this pattern. |

The `tag_pattern` is validated at config load time — an invalid regex raises a configuration error.

### Example

```toml
[baseline]
tag_pattern = "^v\\d+\\.\\d+\\.\\d+$"
```

With this pattern, only semver-style tags like `v1.0.0` or `v2.3.14` are accepted. Running `syntagmax change baseline release-1` would be rejected.

If the `[baseline]` section is omitted or `tag_pattern` is not set, any tag name is accepted.

## AI Settings (`[ai]`)

Configuration for AI-assisted operations such as impact verification (`rms ai verify`).

| Field | Required | Default | Description |
|-------|----------|---------|-------------|
| `agent` | No | `kiro` | Name of the default CLI agent to invoke. |
| `persona` | No | `You are a systems engineer reviewing requirements traceability.` | Persona text injected into AI prompts. |
| `agents_file` | No | — | Path to a custom agent registry YAML file (relative to config file directory). |

For complete details on agent execution, custom registries, and prompt customization, see the [AI Reference](ai.md).

### Example

```toml
[ai]
agent = "kiro"
persona = "You are a systems engineer reviewing requirements traceability."
agents_file = "custom-agents.yaml"
```

## Full Example

```toml
base = ".."
log_level = "info"

[[input]]
name = "requirements"
dir = "requirements/REQS"
driver = "obsidian"

[[input]]
name = "implementation"
dir = "app/src/main"
driver = "text"
atype = "SRC"
filter = "**/*.kt"

[metrics]
enabled = true

[metamodel]
filename = "project.syntagmax"

[trace]
plugins = ["tsv-export"]

[baseline]
tag_pattern = "^v\\d+\\.\\d+\\.\\d+$"

[ai]
agent = "kiro"
persona = "You are a systems engineer reviewing requirements traceability."
# agents_file = "custom-agents.yaml"
```
