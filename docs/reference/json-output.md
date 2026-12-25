# JSON Output (`--json`)

The global `--json` flag makes reporting commands emit machine-readable JSON instead of Markdown (or CSV for `trace`). Without the flag nothing changes.

```bash
syntagmax --json analyze
syntagmax --json analyze --output console | jq '.error_count'
syntagmax --json change report --base HEAD~1 --target HEAD --output console
syntagmax --json trace --child REQ --parent SYS --output console
```

`--json` is a global option: put it before the command name. It is CLI-only (no configuration key).

## Supported commands

| Command | JSON output |
|---------|-------------|
| `analyze` | Report with errors, metrics and (when the step produces them) impact and task data |
| `change report` | Change report; supports `--summary`, `--single` and `--include-non-artifact` |
| `trace` | Traceability matrix |
| `publish` | **Rejected** with an error: a published document is Markdown, not a report |
| `init`, `edit`, `ci`, `ai`, `mcp`, `schema`, `change baseline` | Produce no report and ignore the flag |

## Output location

| Command | Default file | Explicit `--output` | `--output console` |
|---------|--------------|---------------------|--------------------|
| `analyze` | `<output_path>/report.json` | used as given (a file) | JSON on stdout |
| `trace` | `<output_path>/trace/trace-<from>-<to>-<date>.json` | used as given (a file); `--delimiter` is ignored | JSON on stdout |
| `change report` | one `<record>-<base>-to-<target>-<date>[-summary].json` per input record in `<output_path>/change/` | a **directory** (as in Markdown mode) | one JSON document with all records |
| `change report --single` | `change-<base>-to-<target>-<date>[-summary].json` in the output directory | the file path as given | one JSON document with all records |

`change report --json` always emits one entry in `records` per input record, with all counters at zero when nothing changed. `"records": []` appears only when the project has no input records.

When `[trace] plugins` are configured, the plugins take over exactly as without `--json`; a note on stderr states that `--json` does not apply to plugins.

## stdout and stderr

In `--json` mode, status messages, warnings and log output (both rich messages and Python `logging`) are written to **stderr**. With `--output console`, stdout contains exactly one JSON document, so it can be piped straight into other tools. Text is UTF-8 and is not ASCII-escaped.

## Exit codes

Exit codes do not depend on the output format. `analyze --json` and `trace --json` exit with `1` (`VALIDATION_ERROR`) when domain/extraction errors are present, and any fatal error writes its message exclusively to **stderr** (leaving stdout empty if aborted before report emission) and exits with its class-specific code (`2`, `66`, `74`, `76`, `77`, `78`, etc.). See the [Exit Codes Reference](exit-codes.md).

## Common structure

Every document is an object with:

| Key | Description |
|-----|-------------|
| `schema_version` | Integer, currently `1`. Incremented on breaking changes |
| `command` | `analyze`, `change` or `trace` |

Keys are lowercase `snake_case` and are never localized. Text values (such as error messages) follow `--lang`.

## JSON Schemas

Schemas (JSON Schema draft 2020-12) ship with the package in `src/syntagmax/resources/schemas/`:

- `analyze.schema.json`
- `change.schema.json`
- `trace.schema.json`

The examples below are validated against these schemas by the test suite.

## `analyze`

| Key | Description |
|-----|-------------|
| `error_count` | Number of errors (the same number that decides the exit code) |
| `errors[]` | `message`, `category` (`extraction`, `structure`, `schema`, `attribute`, `reference`, `trace`, `duplicate`), `input_record`, `artifact_id`, `artifact_type`, `file_path`, `line_range` (`[start, end]` or `null`) |
| `metrics` | Project metrics object, or `null` if the target step does not compute them |
| `metrics_by_input[]` | `{input, metrics}` per input record, or `null` |
| `impact` | Impact analysis object, or `null` |
| `tasks_summary` | Task generation summary, or `null` |
| `tree_text` | Artifact tree text when `--render-tree` is used, otherwise `null` |

```json analyze
{
  "schema_version": 1,
  "command": "analyze",
  "error_count": 1,
  "errors": [
    {
      "message": "Attribute 'ref' value 'NOPE-9' refers to an unknown artifact ID 'NOPE-9'",
      "category": "reference",
      "input_record": "reqs",
      "artifact_id": "REQ-1",
      "artifact_type": "REQ",
      "file_path": "reqs/a.md",
      "line_range": [1, 7]
    }
  ],
  "metrics": {
    "total_requirements": 1,
    "requirements_by_status": [{"status": "UNKNOWN", "count": 1}],
    "requirements_without_verify_pct": 100.0,
    "requirements_with_tbd_pct": 0.0
  },
  "metrics_by_input": null,
  "impact": null,
  "tasks_summary": null,
  "tree_text": null
}
```

## `change`

Top level: `base_revision`, `target_revision` (as given on the command line), `generated_at`, `summary` (`true` for `--summary`: content is omitted) and `records[]`, one entry per input record.

Each record has:

| Key | Description |
|-----|-------------|
| `record_name` | Input record name |
| `summary` | Counters, as in the Markdown summary |
| `file_diffs[]` | `path`, `status` (`added`, `removed`, `modified`, `renamed`), `old_path` |
| `artifacts` | `added[]` / `removed[]` (`id`, `type`, `file_path`, `fields`), `modified[]` (`id`, `type`, `file_path`, `content_changed`, `changed_fields` as `{name: {before, after}}`, `before_text`, `after_text`) |
| `text_fragments[]` | With `--include-non-artifact`: `status`, `file_path`, `marker`, `old_lines`, `new_lines`, `old_content`, `new_content` |
| `binary_artifacts[]` | Sidecar/image artifacts: `id`, `type`, `file_path`, `status`, `binary_changed`, `hash_base`, `hash_target`, `base_properties`, `target_properties`, `field_changes`. Images are referenced by path and never embedded |
| `extraction_errors[]` | `file_path`, `error_message`, `fallback_diff` |

With `--summary`, texts, field values and fallback diffs are omitted (ids, types, paths, statuses and counters stay).

```json change
{
  "schema_version": 1,
  "command": "change",
  "base_revision": "HEAD~1",
  "target_revision": "HEAD",
  "generated_at": "2026-11-28 13:57 UTC",
  "summary": false,
  "records": [
    {
      "record_name": "one",
      "summary": {
        "files_changed": 1,
        "files_added": 0,
        "files_removed": 0,
        "artifacts_added": 0,
        "artifacts_modified": 1,
        "artifacts_removed": 0,
        "text_fragments_modified": 0,
        "binary_added": 0,
        "binary_modified": 0,
        "binary_removed": 0,
        "extraction_errors": 0
      },
      "file_diffs": [{"path": "ONE/REQ-1.md", "status": "modified", "old_path": null}],
      "artifacts": {
        "added": [],
        "removed": [],
        "modified": [
          {
            "id": "REQ-1",
            "type": "REQ",
            "file_path": "ONE/REQ-1.md",
            "content_changed": true,
            "changed_fields": {"status": {"before": "draft", "after": "active"}},
            "before_text": "Original text",
            "after_text": "Changed text"
          }
        ]
      },
      "text_fragments": [],
      "binary_artifacts": [],
      "extraction_errors": []
    }
  ]
}
```

## `trace`

Mirrors the CSV: `direction`, `child_type`, `parent_type`, `attribute_names` and `records[]` with `record_number`, `lead_id`, `linked_id` and `attributes`. `linked_id` is a string exactly as in the CSV (multiple links are joined with `; ` when `--flat` is used; empty when there is no link).

```json trace
{
  "schema_version": 1,
  "command": "trace",
  "direction": "forward",
  "child_type": "REQ",
  "parent_type": "SYS",
  "attribute_names": ["status"],
  "records": [
    {"record_number": 1, "lead_id": "REQ-1", "linked_id": "SYS-1; SYS-2", "attributes": {"status": "draft"}},
    {"record_number": 2, "lead_id": "REQ-2", "linked_id": "", "attributes": {"status": "active"}}
  ]
}
```
