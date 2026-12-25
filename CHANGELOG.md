# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project uses [Calendar Versioning](https://calver.org/) with the scheme `YYYY.M.D`.

## [Unreleased]

### Added

- Dedicated [Error Behaviour and Exit Codes Reference](docs/reference/exit-codes.md) documenting all CLI exit classes, command-by-command exit codes, stream/logging behaviour, and CI scripting examples (linked from `README.md`)
- `ExitCode` enum and typed `FatalError` / `RMSException` subclasses (`ValidationFailureError`, `UsageFailureError`, `DataInputError`, `GitError`, `ExternalToolError`, `InternalError`, `FileSystemError`, `PluginError`, `WarningsPromotedError`, `ConfigurationError`, `InterruptedExecutionError`) in `syntagmax.errors`
- Embedding API: `Session.metamodel()` returns the project metamodel as a versioned, JSON-serializable dictionary (artifact types in declaration order, attribute value types, mandatory/multiple flags, enum values, conditional rules, trace parents and markers), and `ArtifactView.location` gives each artifact's file and inclusive line range for the `obsidian` and `text` drivers (`None` for other drivers). `Session.capabilities()` now also reports the read token `'location'` for drivers that provide locations, so `text` returns `{'location'}` instead of an empty set ([Embedding API Reference](docs/reference/embedding-api.md))

### Changed

- **Breaking (CLI exit codes):** Revised CLI error handling so each non-successful exit class returns a distinct numerical exit code (`0` success, `1` domain validation, `2` CLI usage, `65` input data/precondition, `66` Git/repository, `69` external tool/agent, `70` internal error, `74` filesystem I/O, `76` plugin error, `77` warnings promoted via `--warnings-as-errors`, `78` configuration/metamodel, `130` `SIGINT` interruption)
- `syntagmax publish` now exits with `69` (`EXTERNAL_TOOL_ERROR`) when `--docx` or `--pdf` is requested and `pandoc` is missing (after writing Markdown), and exits with `1` (`VALIDATION_ERROR`) after writing output when duplicate explicit block IDs or extraction errors occur
- `syntagmax trace` and `syntagmax edit attrs` now exit with `1` (`VALIDATION_ERROR`) after completing output/edits when artifact extraction or tree errors were encountered

### Fixed

- `edit attrs` and `edit markers renumber` no longer exit with code `0` on invalid CLI option combinations (`2` `USAGE_ERROR`) or missing target sections (`78` `CONFIG_ERROR`)
- Invalid schema values in `config.toml` now report a clean `ConfigurationError` (`78`) without an unhandled Pydantic traceback
- Multi-error fatal failures now display all collected error messages instead of only the first message, and escape Rich markup characters safely

## [2026.12.23] - 2026-12-23

### Added

- `syntagmax init --example` writes the `obsidian-driver` demo project into an empty directory, so users who install from PyPI can try Syntagmax without cloning the repository; the command refuses a non-empty directory
- Library-first embedding facade (`syntagmax.api`): `open_project()` returns a synchronous, thread-safe `Session` exposing structured reads (`get`, `query`, `search`), analysis (`analyse`), and writes (`edit`, `create`, `delete`) over a populated project — hosts consume Syntagmax as a library without re-implementing the core pipeline or constructing CLI-shaped params
- Structured diagnostics: `Session.analyse()` returns a public `Diagnostic` model (severity, artifact ID, rule, category, location, message) mapped from the core's `ReportError`, so hosts aggregate and bind issues without parsing flat strings
- Driver-agnostic write seam with an obsidian implementation: programmatic edit, create, and delete of artifacts on disk (never committed), with per-driver capability introspection via `Session.capabilities()`
- New `impact.task_dir` configuration setting to redirect generated impact tasks — absolute paths honoured as-is, relative paths resolved against the config directory, and unset preserving the current `tasks_dir` behaviour

### Fixed

- `syntagmax init` now writes `outputs/` and `worktrees/` to `.syntagmax/.gitignore`, so generated reports stay out of git and `change report` runs in a new project; the example projects ignore the same folders

## [2026.12.22] - 2026-12-22

### Fixed

- `syntagmax init` now produces a project that `syntagmax analyze` accepts: the generated metamodel uses the `id is ...` rule and the template artifact type matches the generated input
- `syntagmax init` now creates the `REQ/` input folder with one example artifact (`REQ-001.md`) when it is empty or missing

## [2026.12.17] - 2026-12-17

### Added

- Machine-readable output: the global `--json` flag makes `analyze`, `change report` (including `--summary` and `--single`) and `trace` produce JSON instead of Markdown/CSV, with JSON Schemas included and documented in `docs/reference/json-output.md`. With `--output console`, stdout carries a single JSON document and status messages go to stderr. `publish --json` is rejected with a clear error
- New `date` attribute type in the metamodel (`attribute due is mandatory date`): values must be ISO-8601 dates (`YYYY-MM-DD`, optionally with time and timezone); invalid values are reported as attribute errors in English and Russian
- `edit attrs` now works on `simple-markdown` sections; `edit markers renumber --section` reports that sections using other drivers are not applicable

### Changed

- `syntagmax analyze` now exits with code 1 when the report contains errors, so CI pipelines can gate on analysis results. Warnings and errors suppressed by `--suppress-tracing` do not count. **Existing CI jobs that tolerated analysis errors will now fail**
- A non-breaking space (NBSP) in the free-text contents of an artifact is now a warning instead of an error, so attribute operations on the artifact succeed; an NBSP in attributes is still an error
- Generated CI workflows (`ci install analyze`) now upload the report even when analysis fails

### Fixed

- A malformed or impossible date in `simple-markdown` frontmatter (e.g. `due: 2026-02-30`) is now reported as an extraction error instead of crashing the run
- `edit attrs -o del` no longer counts artifacts that lack the attribute as modified; they are reported as skipped
- `change report --json` always emits one record per input record, with zero counters when nothing changed
- Editing `simple-markdown` files now preserves CRLF line endings and a UTF-8 BOM
- An NBSP inside the frontmatter of a `simple-markdown` file is reported as an NBSP error instead of malformed YAML

## [2026.9.23] - 2026-09-23

### Improved

- Faster traceability export and publishing on large projects
- Clearer package page on PyPI — documentation links now resolve correctly instead of breaking

## [2026.9.16] - 2026-09-16

### Improved

- Faster analysis on large projects through optimised parsing, artifact validation, and traceability tree building

### Fixed

- Correct handling of hyphenated artifact type names in ID schemas

### Removed

- Internal code cleanup removing unused and dead code paths

## [2026.8.18] - 2026-08-18

### Improved

- Significantly expanded automated test coverage across core modules (analysis, tree, tracing, editing, metrics, publishing, change detection)
- Improved change report performance for artifacts with list-valued fields
- Reduced code duplication in CLI configuration loading

### Fixed

- Removed dead code paths and unused internal methods

## [2026.8.13] - 2026-08-13

### Added

- Configurable cross-input duplicate block ID validation — disable false positives when independent input records share marker numbering
- Organised trace and publish outputs into dedicated subdirectories (`trace/`, `publish/`) for cleaner project structure
- New AI agents: Kilo, Codebuff, Amp, CommandCode

### Fixed

- Improved validation for cross-input duplicate configuration values

## [2026.8.10] - 2026-08-10

### Added

- Default publish render configuration — use `_default_` and `_remaining_` sections to avoid repetitive per-attribute publish rules
- Dynamic field expansion via metamodel in publish templates
- Ad-hoc AI agent execution (`--command` option) for running arbitrary prompts through configured agents
- Expanded agent registry with Aider, Cline, Grok, Hermes, Kimi, Pi, and Crush agents
- Full localisation of error messages and analysis reports

### Improved

- Diagnostic warnings for misplaced publish configuration
- Metadata extraction performance via memoisation caches

### Fixed

- Publish configuration diagnostics now correctly identify misplaced settings

## [2026.8.6] - 2026-08-06

### Added

- Local CLI AI agent integration (`syntagmax ai`) — verify impact tasks and perform automated child artifact amendments using local agents (Claude, Copilot, Kiro, Mistral Vibe, OpenCode, Antigravity)
- Added CLI options for agent tools, including `--verbose` for Claude, `--yolo` for Mistral Vibe, and Windows CLI suffix support
- Configurable analysis output directory (`output_path`) and percent-encoded markdown links in reports

### Changed

- Default report output directory updated to `outputs/`
- Default trace matrix export filenames now include directionality and trace metadata
- Improved analysis report formatting, file location UX, and error messages for dirty git worktrees

### Fixed

- Prevent duplicate error records for missing parent trace links
- Resolved path calculations relative to configured output directories

### Removed

- Cleaned up unused internal methods in simple markdown extractor

## [2026.7.30] - 2026-07-30

### Added

- `edit identification` command — renamed and improved artifact ID assignment with non-destructive mode that preserves existing valid IDs
- `--force` flag for `edit identification` to renumber all artifacts sequentially from 1
- GitHub issue templates for bug reports and feature requests

### Fixed

- YAML boolean coercion in change reports — values like `yes`/`no`/`true`/`false` are now correctly compared against custom metamodel enum labels

## [2026.7.27] - 2026-07-27

### Added

- Simple Markdown driver — use plain `.md` files as input sources without Obsidian-specific syntax
- Automatic task generation from impact analysis results (configurable via `tasks_enabled` or `--tasks` flag)
- Unified log level control (`--log` flag) with `debug`, `info`, `warning`, `error`, and `silent` levels
- `--warnings-as-errors` flag to treat warnings as fatal
- Plugin-based trace export — route trace matrices through custom plugins via `[trace] plugins` config

### Fixed

- Exit with non-zero code when Pandoc conversion fails
- Skip null values in list attributes during extraction

### Changed

- Default tasks directory moved to `tasks/`
- Trace plugin API now exposes `record_names` mapping for artifact type resolution

## [2026.7.20] - 2026-07-20

### Added

- `ci` command group for configuring GitHub and GitLab CI/CD pipelines
- Baseline tagging command (`change baseline`) with force-overwrite and dry-run support
- Windows MSI installer packaging with cx_Freeze and dedicated GHA workflow

### Performance

- Pre-compile performance-sensitive regexes in MarkdownExtractor

### Changed

- Update GitHub Actions versions in generated workflows
- Add git dependency to GitLab CI configuration
- MSI artifact name includes branch or tag
- Build-MSI workflow supports automatic releases
- Simplify string formatting in error messages and logs

### Tests

- Add unit tests for `render_tree_markdown`
- Add unit tests for `pprint` utility function

## [2026.7.17] - 2026-07-17

### Added

- Change report command (`change report`) with support for comparing artifacts between Git revisions
- Summary mode for change reports (`--summary` flag)
- Sidecar-managed binary artifact change reporting (images, diagrams)
- Pre-flight validation for input record locations
- Localisation for change reports

### Fixed

- Localise file status strings in change rendering
- Escape artifact IDs and table values to prevent markdown injection
- Prevent HTML interpretation of angle brackets in change reports
- Make sidecar YAML key lookup case-insensitive
- Ensure sidecar extractor values are strings
- Resolve empty changed files section in change report
- Correct line number estimation in change reports
- Replace incorrect `lstrip`/`rstrip` with `removeprefix`/`removesuffix`
- Implement `--no-git` flag logic
- Fix potential trailing markdown backticks in model responses
- Simplify mandatory attribute logic by ignoring conditions
- Allow `id` attribute in mandatory attribute list
- Resolve missing images in multi-record DOCX publication
- Ensure robust pandoc subprocess execution on Windows
- Redact OpenAI header debug output and harden header logging

### Security

- Redact sensitive headers, bodies, URLs, and failure responses in AI provider logs
- Fix unredacted Gemini API request body logging

### Changed

- Restructure change report to group changes by file
- Update content comparison to use artifact fields
- Make worktree gitignore check path-agnostic
- Format undefined artifact IDs with backticks in reports

### Performance

- Precompute and cache truthy sets in `evaluate_condition`
- Optimise `get_artifact_field_value` case-insensitive lookups via lazy caching
- Optimise case-insensitive field exclusion in `render_artifact_fallback`
- Cache regex compilation and optimise string concatenation

### Refactored

- Reduce cyclomatic complexity in markdown extraction, BedrockProvider, and `_validate_attributes`
- Add PEP 257 docstrings to AI provider modules
- Clean up unused imports and dead code in change report generation
- Log a warning when `git_utils.is_dirty` catches Git exceptions

## [2026.7.13] - 2026-07-13

### Added

- Attribute presence mode for publishing (show/hide attributes based on presence)
- Image reference rewriting in artifact rendering
- Configurable table spacing for published output
- `edit markers renumber` command for sequential marker ID assignment
- `strict_line_breaks` configuration for Obsidian driver (off/auto modes)
- Global publish configuration support
- Configurable removal modes for Obsidian element exclusion
- Identified text blocks (block ID generation in markdown extractor)
- TOML-based publishing configuration
- Content files support for headingless rendering
- Obsidian attachment folder integration (reads `.obsidian/app.json`)
- Hierarchical heading depth for document content
- Pre-publishing filter plugin hook (`filter_block`)
- Automatic image resolution and copying for published documents
- Configurable DOCX templates for Pandoc export
- Hierarchical path-based headings for published documents
- Regression tests for forward trace type filtering

### Fixed

- Remove automatic alt text generation for images
- Handle missing text fields in markdown extraction
- Preserve line endings and handle unclosed fences
- Detect and report conflicting nominal revisions in parent links
- Bound terminator search to next marker in markdown parser
- Constrain YAML search when `[/MARKER]` terminator is absent
- Deduplicate ParentLinks in `populate_pids`
- Propagate ancestors transitively in `gather_ancestors`
- Filter wrong-type parents from trace matrix
- Constrain YAML block search to segment boundaries
- Prevent Gemini API key exposure in logs and URLs
- Resolve TBD detection failure for list-valued fields
- Use ruamel.yaml for robust artifact attribute updates
- Resolve line update ordering in edit operations

### Changed

- Improved fragment marker parsing and validation
- Improved blank line consumption logic
- Improved Pandoc template resolution for individual record exports
- Moved block ID generation to markdown extractor
- Removed dead helper functions and imports in render module

## [2026.7.6] - 2026-07-06

Initial public release.

### Added

- Core analysis pipeline with DAG-based execution (extract → tree → impact → metrics)
- Obsidian, Markdown, Text, and Sidecar artifact extractors
- Metamodel DSL with attribute types: string, integer, boolean (with custom values), enum, and reference
- Support for multiple attributes, comma-separated enums, and multi-value parent references
- Marked text fragments (Obsidian driver): `[COM]`, `[NOTE]`, etc.
- Git revision extraction via `git blame` for artifact change history
- Impact analysis: via-commit (revision pinning) and via-timestamp modes
- Traceability matrix export (CSV/TSV) with forward/reverse, flat mode, left outer join, and plugin hook
- Publishing pipeline: block-tree rendering to Markdown with Pandoc DOCX/PDF conversion
- Publishing configuration: per-record output, `--single` consolidated mode, `--date-suffix`
- Plugin system: local file and package entry-point plugins with `transform_blocks`, `transform_markdown`, and `export_trace` hooks
- Bulk attribute manipulation (`edit attrs`): add/del/replace with CSV import support
- Artifact renumbering (`edit renumber`) with configurable ID schemas
- Unified Markdown report output (errors, tree, metrics, impact, AI analysis)
- MCP server with `list_artifacts`, `search_artifacts`, and `get_artifact_content` tools
- `syntagmax init` command for project scaffolding
- Localisation support via Babel
- Project metrics: requirement coverage, TBD detection, status tracking
