# Error Behaviour and Exit Codes Reference

Syntagmax assigns a **distinct numerical process exit code** to every non-successful failure class. CI pipelines, shell scripts, and external wrappers (such as editors or GUI hosts invoking the CLI) can inspect `$?` / `$LASTEXITCODE` to distinguish domain requirement errors from CLI usage mistakes, configuration bugs, Git repository issues, plugin failures, or missing external tools.

---

## Summary of Exit Codes

Codes `0–2` and `130` follow standard POSIX and Click CLI conventions. Codes `65–78` follow a BSD `<sysexits.h>`-inspired scheme so operational failure classes never collide with domain validation failures (`1`) or CLI syntax errors (`2`).

| Exit Code | `ExitCode` Enum | Exception Class (`syntagmax.errors`) | Origin / Inspiration | Failure Class |
|----------:|-----------------|--------------------------------------|----------------------|---------------|
| `0` | `OK` | — | `EX_OK` / POSIX | **Success** — operation completed with no errors |
| `1` | `VALIDATION_ERROR` | `ValidationFailureError` *(or error count > 0)* | CI gate convention | **Domain / Artifact Validation Error** — extraction, schema, attribute, reference, trace, or block ID errors in project artifacts |
| `2` | `USAGE_ERROR` | `click.UsageError` / `UsageFailureError` | POSIX / Click | **CLI Usage Error** — unknown flag/command, bad argument value, missing required option, or incompatible flag combination |
| `65` | `DATA_ERROR` | `DataInputError` (`ExampleInitError`) | `EX_DATAERR` | **Input Data / Workspace Precondition Error** — malformed runtime input file (CSV, impact task), failed post-edit integrity check, or non-empty target directory |
| `66` | `GIT_ERROR` | `GitError` | `<sysexits.h>` range | **Git / Repository Error** — not a Git repo, Git < 2.5, unignored `worktrees/`, record outside repo boundary, unknown revision, dirty baseline repo, or tag failure |
| `69` | `EXTERNAL_TOOL_ERROR` | `ExternalToolError` | `EX_UNAVAILABLE` | **External Tool / Agent Error** — external subprocess (`pandoc` or AI CLI agent) not found on `PATH`, timed out, or exited non-zero |
| `70` | `INTERNAL_ERROR` | `InternalError` | `EX_SOFTWARE` | **Internal Software Error** — unhandled internal exception (prints traceback) or incomplete package installation |
| `74` | `IO_ERROR` | `FileSystemError` / `OSError` | `EX_IOERR` | **Filesystem / I/O Error** — OS-level file read, write, or permission failure |
| `76` | `PLUGIN_ERROR` | `PluginError` | `EX_PROTOCOL` | **Plugin Error** — plugin missing, failed to import, missing required hook, raised an exception, or violated hook return-type contract |
| `77` | `WARNINGS_ERROR` | `WarningsPromotedError` | `<sysexits.h>` range | **Warnings Promoted to Error** — command otherwise succeeded, but warnings were emitted while `--warnings-as-errors` / `warnings_as_errors = true` was active |
| `78` | `CONFIG_ERROR` | `ConfigurationError` (`UnsupportedOperation`) | `EX_CONFIG` | **Configuration / Metamodel Error** — missing or invalid `config.toml`, `.syntagmax` metamodel, `publish.yaml`/`publish.toml`, DOCX template, AI agent registry, or target section/driver |
| `130` | `INTERRUPTED` | `InterruptedExecutionError` / `KeyboardInterrupt` | POSIX `128 + SIGINT` | **Interrupted** — execution cancelled by user (`Ctrl+C` / `SIGINT`) |

---

## Error Architecture: Accumulated vs. Fatal Errors

Syntagmax separates issues into two operational modes:

```mermaid
flowchart TD
    Invoke["CLI Invocation (syntagmax ...)"] --> Parse["CLI Option Parsing"]
    Parse -->|"invalid flags / args"| E2["Exit 2 (USAGE_ERROR)"]
    Parse --> Config["Load Config, Metamodel & Plugins"]
    Config -->|"invalid config / metamodel"| E78["Exit 78 (CONFIG_ERROR)"]
    Config -->|"plugin load failure"| E76["Exit 76 (PLUGIN_ERROR)"]
    Config --> Run["Execute Command Pipeline"]
    Run -->|"input data / precondition"| E65["Exit 65 (DATA_ERROR)"]
    Run -->|"git / worktree / tag"| E66["Exit 66 (GIT_ERROR)"]
    Run -->|"pandoc / AI agent"| E69["Exit 69 (EXTERNAL_TOOL_ERROR)"]
    Run -->|"OS read / write"| E74["Exit 74 (IO_ERROR)"]
    Run -->|"plugin hook failure"| E76
    Run -->|"unhandled bug"| E70["Exit 70 (INTERNAL_ERROR)"]
    Run --> Done{"Validation errors > 0?"}
    Done -->|"yes (output written first)"| E1["Exit 1 (VALIDATION_ERROR)"]
    Done -->|"no"| WAE{"--warnings-as-errors & warnings?"}
    WAE -->|"yes"| E77["Exit 77 (WARNINGS_ERROR)"]
    WAE -->|"no"| E0["Exit 0 (OK)"]
```

1. **Accumulated Domain Validation Errors (`ExitCode.VALIDATION_ERROR = 1`)**:
   - Commands that inspect or process artifacts accumulate as many domain errors as possible in a single run rather than stopping on the first issue.
   - Reporting and bulk-processing commands (`analyze`, `publish`, `trace`, `edit attrs`) **complete their primary output or valid edits first**, and then exit with code `1` so reports and artifacts remain available for inspection in CI.
   - Safety-critical commands that must not operate on an invalid model (`edit identification`, `mcp run`) abort before modifying files or starting the server and exit with code `1`.
2. **Fatal Operational Errors (`65–78`)**:
   - Conditions where continuing execution would be impossible, unsafe, or meaningless raise a typed `FatalError` subclass, display all collected error messages, clean up logging/worktrees, and exit immediately with the class-specific exit code.

---

## Detailed Exit Class Reference

### `0` — `OK` (Success)

Returned when the command completes its work with zero errors (and, when `--warnings-as-errors` is active, zero warnings).

Also returned for intentional no-op / informational completions:
- `--help` and `--version`
- `--dry-run` previews (`edit identification`, `edit attrs`, `edit markers renumber`, `change baseline`)
- `ai verify` when the target task is already closed (`status != "open"`) or remains `open` after an uncertain verification verdict
- `edit markers renumber --section <name>` when targeting an existing non-Obsidian section (prints a "not applicable" notice and skips)

---

### `1` — `VALIDATION_ERROR` (Domain / Artifact Validation Error)

Returned when project artifacts, source blocks, or traceability relationships violate extraction or metamodel rules:

- **`analyze`**: `report.errors` is non-empty (extraction errors, structure/cycle errors, ID schema mismatches, disallowed/missing/invalid attributes, broken references, trace rule violations, duplicate artifact IDs, or dirty worktree during Git revision extraction without `--allow-dirty-worktree`). The Markdown or JSON report is written before exiting `1`. Errors suppressed via `--suppress-tracing` do not count.
- **`publish`**: Duplicate explicit block IDs (`Duplicate block ID ...`) or artifact extraction `ErrorBlock`s occur in the published inputs. Markdown output and copied images are written before exiting `1` (unless Pandoc conversion is also requested and fails, in which case `69` takes effect).
- **`trace`**: Artifact extraction, duplicate ID detection, parent link population, or tree construction encounters errors. The CSV, TSV, JSON, or plugin trace export is completed first, then the process exits `1`.
- **`edit attrs`**: Valid artifacts in the target section are updated (or previewed with `--dry-run`), and if any files produced extraction errors during artifact loading, the process exits `1` afterward.
- **`edit identification`**: Extraction fails with errors, or a resolved artifact ID template contains multiple `{num}` macros. Aborts before writing any files and exits `1`.
- **`mcp run`**: Startup model extraction or validation finds errors. Refuses to start serving invalid requirements and exits `1`.

---

### `2` — `USAGE_ERROR` (CLI Usage & Argument Error)

Returned when command-line syntax, option values, or flag combinations are invalid. No project files are modified.

Examples:
- Unknown command or option (e.g. `syntagmax --unknown`), missing required option (e.g. `trace` without `--child`/`--parent`, `change report` without `--base`/`--target`), invalid `Choice` value (e.g. `--log trace`, `--lang fr`, `analyze unknown_step`), or non-existent `--cwd` directory.
- `publish` with `--json` (published documents are Markdown, not JSON reports).
- `publish` with neither `RECORDS` nor `--all`, or combining `--single` with `--date-suffix`.
- `edit identification` with neither `--all` nor `--atype`, or both `--all` and `--atype`.
- `edit attrs` with `-o del` / `-o replace` and no `--name`; `-o add` with `--value` and no `--name`; or `-o replace` with neither `--value` nor `--csv`.
- `edit markers renumber` with neither `--all` nor `--section`, or both `--all` and `--section`.
- `ai verify` with both `--agent` and `--command`, or `--command` lacking the `{prompt}` placeholder.

---

### `65` — `DATA_ERROR` (Input Data & Workspace Precondition Error)

Returned when runtime data files passed to a command are missing or malformed, or when workspace directory preconditions are not met:

- **`init --example`**: Target directory already exists as a file or is non-empty.
- **`edit attrs --csv`**: CSV file does not exist, is empty/headerless, lacks the configured `--csv-id-column` or `--csv-value-column`, has invalid UTF-8 encoding, or fails CSV parsing.
- **`ai verify`**:
  - Task file does not exist, has missing/malformed YAML frontmatter, lacks required `Parent` / `Child` metadata fields, or has an unsupported task ID prefix (only `TASK-IMPACT-*` is supported).
  - Post-edit verification fails (`validate_task_post_edit`: task frontmatter corrupted, task ID modified, invalid status, or missing `## Verification Report` section).
  - Post-amendment child integrity check fails (`validate_child_post_edit`: child file deleted, emptied, or frontmatter corrupted).

---

### `66` — `GIT_ERROR` (Git & Repository Error)

Returned when a Git repository precondition, revision lookup, worktree operation, or baseline tag operation fails:

- **`change report`**:
  - Project directory is not inside a Git repository.
  - Installed Git version is older than `2.5` (required for `git worktree`).
  - `.syntagmax/worktrees/` is not ignored by Git (`.gitignore` safety check).
  - One or more input records lie outside the Git repository working tree.
  - `--base` or `--target` revision cannot be resolved.
  - `git worktree add` fails.
- **`change baseline`**:
  - An input record is not inside a Git repository, no repositories are discovered, or a discovered repository lies outside the project `base` directory boundary.
  - Any discovered repository has uncommitted changes or untracked files.
  - Tag name does not match `[baseline] tag_pattern`.
  - Tag already exists in one or more repositories and `--force` was not passed.
  - `git tag` creation fails (after rolling back tags created earlier in the same run).

---

### `69` — `EXTERNAL_TOOL_ERROR` (External Tool / Agent Failure)

Returned when an external executable invoked by Syntagmax is missing, times out, or exits with a non-zero status:

- **`publish --docx` / `--pdf`**:
  - `pandoc` executable is not found on `PATH` when `--docx` or `--pdf` was explicitly requested (the Markdown output and copied images are still written first).
  - `pandoc` conversion exits with a non-zero status or times out after 120 seconds (in multi-record mode, all records are attempted before exiting `69`).
- **`ai verify`**:
  - Configured or ad-hoc AI agent executable is not found on `PATH`.
  - The AI agent subprocess exits with a non-zero return code.

---

### `70` — `INTERNAL_ERROR` (Internal Software Error)

Returned when an unexpected internal exception escapes execution or the Syntagmax installation is incomplete:

- Any unhandled Python `Exception` (prints `Internal error: ...` and a full traceback to `stderr`).
- Internal pipeline step invariant failure.
- `init --example` when the packaged `obsidian-driver` resource directory is missing from the installation.

---

### `74` — `IO_ERROR` (Filesystem / I/O Error)

Returned when an OS-level filesystem operation (`OSError`, `PermissionError`, disk full, locked path) fails while reading configuration/input files or writing reports, published documents, trace matrices, task files, CI workflows, or edited artifacts.

---

### `76` — `PLUGIN_ERROR` (Plugin Error)

Returned when plugin discovery, loading, or hook execution fails:

- Local plugin file (`plugins/<name>.py` or `plugins/<name>/__init__.py`) is not found or raises an exception during import.
- Package plugin entry-point is missing from the `syntagmax.plugins` group, fails to load, or does not resolve to a Python module.
- A plugin referenced via `--pre-filter` (`publish`) or `[trace] plugins` (`trace`) is not found among enabled `[[plugin]]` entries.
- A plugin does not implement the required hook (`filter_block` for `--pre-filter`, `export_trace` for `[trace] plugins`).
- Any plugin hook (`transform_blocks`, `transform_markdown`, `filter_block`, `export_trace`) raises an unhandled exception or returns a value of the wrong type.

---

### `77` — `WARNINGS_ERROR` (Warnings Promoted to Error)

Returned when `--warnings-as-errors` (CLI) or `warnings_as_errors = true` (`config.toml`) is active, one or more `WARNING`-level log messages were emitted during execution, **and** the command did not fail with a higher-priority error.

---

### `78` — `CONFIG_ERROR` (Configuration & Metamodel Error)

Returned when project/global configuration, metamodel definitions, publishing templates, or targeted config sections/drivers are missing or invalid:

- **Main / global `config.toml`**: File does not exist, contains invalid TOML syntax, or fails schema validation (e.g. invalid `log_level`, unsupported `language`, invalid `strict_line_breaks`, invalid `exclude_elements`, invalid `[baseline] tag_pattern` regex, missing `[[input]]`).
- **Semantic config rules**: `strict_line_breaks = "auto"` without `integration = true`; fragment `markers` configured on a non-Obsidian driver; invalid/duplicate marker names; marker colliding with the artifact marker or a metamodel attribute; unknown `driver` in `[[input]]`.
- **Metamodel (`.syntagmax`)**: Metamodel file missing, DSL syntax error, invalid placeholder, missing mandatory `id` or `contents` rule, invalid conditional anchor, or multiple `{num}` macros in an `id` schema.
- **Publish config & templates**: Explicit `publish` config file not found; unsupported file extension; malformed YAML/TOML or schema validation error in `publish.yaml`/`publish.toml`; both `publish.yaml` (or `.yml`) and `publish.toml` present in `.syntagmax/`; missing DOCX reference template (`--docx-template` or `docx-template`); or invalid input record name for output filename (e.g. `.` or `..`).
- **Target section / driver / agent lookup**:
  - `publish <RECORD>`: named input record not found in `config.toml`.
  - `edit attrs -s <SECTION>`: section not found; section uses an unsupported driver (only `obsidian` and `simple-markdown` are supported); `--type field` used on `simple-markdown`; or metamodel-driven `add` (omitting `--name`) when no metamodel is configured.
  - `edit markers renumber --section <SECTION>`: section not found in `config.toml` or is an Obsidian section with no `markers` configured.
  - `ai verify`: custom `agents_file` missing or invalid YAML, missing `"agents"` key, or unknown agent name.

---

### `130` — `INTERRUPTED` (`SIGINT` / `Ctrl+C`)

Returned when the user interrupts execution with `Ctrl+C` (`KeyboardInterrupt`). Syntagmax cleans up temporary resources (such as detached Git worktrees and logging handlers), prints `Interrupted.` (unless `--log silent` is set), and exits with `130` (`128 + SIGINT`).

---

## Command-by-Command Exit Code Matrix

Every command can also exit with `2` (`USAGE_ERROR`), `70` (`INTERNAL_ERROR`), `74` (`IO_ERROR`), `77` (`WARNINGS_ERROR`), or `130` (`INTERRUPTED`). The table below lists the primary command-specific exit codes:

| Command | `0` | `1` | `2` | `65` | `66` | `69` | `76` | `78` |
|---------|:---:|:---:|:---:|:----:|:----:|:----:|:----:|:----:|
| `init` | ✓ | | ✓ | ✓ (`--example` non-empty) | | | | |
| `analyze` | ✓ | ✓ (report errors) | ✓ | | | | ✓ (plugin load) | ✓ |
| `publish` | ✓ | ✓ (block/extract errors) | ✓ (`--json`, flags) | | | ✓ (Pandoc) | ✓ (load / hooks) | ✓ (config / record / template) |
| `trace` | ✓ | ✓ (extract/tree errors) | ✓ | | | | ✓ (load / `export_trace`) | ✓ |
| `change report` | ✓ | | ✓ | | ✓ (repo / worktree / rev) | | ✓ (plugin load) | ✓ |
| `change baseline` | ✓ | | ✓ | | ✓ (repo / dirty / tag) | | ✓ (plugin load) | ✓ |
| `edit identification` | ✓ | ✓ (extract / schema) | ✓ | | | | ✓ (plugin load) | ✓ |
| `edit attrs` | ✓ | ✓ (extract errors) | ✓ | ✓ (`--csv`) | | | ✓ (plugin load) | ✓ (config / section / driver) |
| `edit markers renumber` | ✓ | | ✓ | | | | ✓ (plugin load) | ✓ (config / section) |
| `ai verify` | ✓ | | ✓ | ✓ (task / integrity) | | ✓ (agent) | ✓ (plugin load) | ✓ (config / registry / agent) |
| `mcp run` | ✓ | ✓ (model errors) | ✓ | | | | ✓ (plugin load) | ✓ |
| `schema config` / `publish` | ✓ | | ✓ | | | | | |
| `ci install analyze` / `publish` | ✓ | | ✓ | | | | | |

---

## Precedence, Streams, and Verbosity

### Precedence Rules

1. **Fatal operational errors (`2`, `65`, `66`, `69`, `70`, `74`, `76`, `78`, `130`)** halt execution at the point of failure and always return their specific code.
2. **Domain validation errors (`1`) take precedence over promoted warnings (`77`)**. If `analyze` (or `publish`, `trace`, `edit attrs`) encounters both domain errors and warnings while `--warnings-as-errors` is active, the process exits with `1` (`VALIDATION_ERROR`). Code `77` (`WARNINGS_ERROR`) is returned only when the run was otherwise error-free.

### `--json` Output Stream Isolation

When `--json` is active, all human-readable status messages, warnings, Python log records, and fatal error messages are written exclusively to **`stderr`**. `stdout` contains either a single valid JSON document (even when exiting `1` on validation errors or `77` on promoted warnings) or zero bytes (when a fatal error aborts execution before report emission).

### `--log silent` Behaviour

When `--log silent` (or `log_level = "silent"` in `config.toml`) is active, console log and fatal error diagnostic messages are suppressed while the numerical exit code is preserved unchanged.

---

## CI and Scripting Examples

### Bash (GitHub Actions / GitLab CI)

```bash
syntagmax analyze
status=$?

case $status in
  0)
    echo "Requirements validation passed."
    ;;
  1)
    echo "Validation errors found — inspect .syntagmax/outputs/report.md"
    exit 1
    ;;
  77)
    echo "Warnings promoted to failure (--warnings-as-errors)."
    exit 77
    ;;
  78)
    echo "Configuration or metamodel error — fix .syntagmax/config.toml or .syntagmax file."
    exit 78
    ;;
  *)
    echo "Operational failure (exit code $status)."
    exit $status
    ;;
esac
```

### PowerShell

```powershell
syntagmax publish --all --single --docx
switch ($LASTEXITCODE) {
    0  { Write-Host "Published cleanly." }
    1  { Write-Warning "Published with block/extraction errors (exit 1)."; exit 1 }
    69 { Write-Error "Pandoc missing or conversion failed (exit 69)."; exit 69 }
    76 { Write-Error "Publish plugin failed (exit 76)."; exit 76 }
    78 { Write-Error "Publish/project configuration error (exit 78)."; exit 78 }
    default { exit $LASTEXITCODE }
}
```

---

## Library Embedding (`syntagmax.errors`)

When embedding Syntagmax in Python via [`syntagmax.api`](embedding-api.md), you can import `ExitCode` and catch either the broad `FatalError` / `RMSException` base classes or any specific error subclass:

```python
from syntagmax import api
from syntagmax.errors import (
    ConfigurationError,
    ExitCode,
    FatalError,
    GitError,
    PluginError,
)

try:
    session = api.open_project('.syntagmax/config.toml')
    result = session.analyse()
except ConfigurationError as err:
    # err.exit_code == ExitCode.CONFIG_ERROR (78)
    print('Bad configuration:', err.errors)
except PluginError as err:
    # err.exit_code == ExitCode.PLUGIN_ERROR (76)
    print('Plugin problem:', err.errors)
except FatalError as err:
    # Catches all fatal subclasses (backward-compatible)
    print(f'Fatal error (code {err.exit_code}):', err.errors)
```
