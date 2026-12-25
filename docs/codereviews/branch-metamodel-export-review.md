# Branch Review: metamodel-export - Machine-readable metamodel and artifact location

**Reviewed**: 2026-12-25
**Author**: Boris Resnick
**Branch**: metamodel-export -> main
**Decision**: APPROVE

## QA & Verification Guidance

### Risk Assessment & Migration Notes

- **Backward-incompatible contract change in `Session.capabilities()`**: `obsidian` now returns `{'edit', 'create', 'delete', 'location'}` (was `{'edit', 'create', 'delete'}`) and `text` now returns `{'location'}` (was `set()`). Hosts asserting exact equality on `capabilities()` must update their checks; membership checks (e.g., `'edit' in caps`) are unaffected.
- **Additive field on `ArtifactView`**: `location: dict[str, object] | None = None` is optional and defaulted, so existing callers constructing `ArtifactView` without `location` continue to work unchanged.
- **Write seam and diagnostics safety**: `LineLocation.loc_lines` is intentionally untouched; inclusive end lines are carried in the new optional `LineLocation.content_end` field. `edit`/`create`/`delete` and diagnostic ranges keep their existing semantics.
- **No migration required for `project.syntagmax` or `config.toml`**: Projects without a metamodel return `{"schema_version": 1, "artifact_types": []}`. Implicitly injected `TASK` types are handled without modifying `src/syntagmax/tasks.py`.

### Behavioral Changes to Verify

- `Session.metamodel()` returns `schema_version: 1` and `artifact_types` in `project.syntagmax` declaration order, with `marker` taken from the first `obsidian` input record for each `atype` (`null` otherwise), `builtin: true` on `id`/`contents`, `values` on `enum`, `custom_values` on booleans that define them, `to_parent` on `reference`, `schema` on `id` rules with a schema, and `rules` only when an attribute has conditional or multiple rules.
- `Session.metamodel()` is read-only, takes no lock, does not populate `Session._cache`, and returns fresh containers on every call.
- `ArtifactView.location` is populated identically across `get`, `query`, and `search` for `obsidian` and `text`, and is `None` for `ipynb`, `simple-markdown`, `sidecar`, and any extractor with `LOCATION_SUPPORT = False`.
- `end_line` is 1-based and inclusive for YAML-, `[/TAG]`-, blank-line-, heading-, next-marker-, and EOF-terminated artifacts (with and without trailing newline, LF and CRLF).
- `NotebookLocation.content_end` remains `None` and `NotebookLocation.loc_cell` is preserved.

### Testing Hints for QA

- Verify `Session.metamodel()` across projects with `tasks_enabled = true` (e.g., `example/obsidian-driver`), with no metamodel configured (e.g., `example/plugin-demo`), and with custom boolean values / `id ... as <schema>` / multi-target `trace` rules.
- Verify multi-artifact editing and deletion on a file containing blank-line- and heading-terminated artifacts still leaves neighboring artifacts and prose intact.
- Check host code consuming `Session.capabilities('text')` for any `if not caps:` / `caps == set()` checks that were previously used as a proxy for "not writable".

## Technical Summary

This branch adds two read-only capabilities to `syntagmax.api` without altering core extraction boundaries or the write seam:

1. **Metamodel export**: Adds `SCHEMA_VERSION = 1` and `metamodel_to_dict(metamodel, input_records)` in `src/syntagmax/metamodel.py`, wired through `Session.metamodel()` in `src/syntagmax/api.py`. It copies all containers defensively, preserves declaration order, handles conditional/repeated rules and trace targets, and tolerates `IMPLICIT_TASK_METAMODEL` (which omits `artifact_name`/`id_rule`/`condition` and uses `'values'` instead of `'allowed'`).
2. **Artifact location**: Adds optional `LineLocation.content_end: int | None = None` in `src/syntagmax/artifact.py`, computes it in `MarkdownExtractor._extract_blocks_from_markdown` via `start_line + segment.rstrip('\r\n').count('\n')` while leaving `loc_lines` untouched, and assigns it only when `type(artifact.location) is LineLocation` (excluding `NotebookLocation`). Adds `Extractor.LOCATION_SUPPORT: bool = False`, opted in by `ObsidianExtractor` and `TextExtractor`. Adds `ArtifactView.location` and includes `'location'` in `Session.capabilities()` when `LOCATION_SUPPORT` is `True`.
3. **Docs & tests**: Updates `docs/reference/embedding-api.md` and `CHANGELOG.md`, updates the two existing capability tests in `tests/test_api.py`, adds a `content_end`/`loc_cell` assertion in `tests/test_ipynb_extractor.py`, and adds focused test suites in `tests/test_metamodel_export.py`, `tests/test_markdown_content_end.py`, and `tests/test_api_metamodel_location.py`.

All 6 example projects in `example/` produce `Session.metamodel()` output that round-trips cleanly through `json.dumps`/`json.loads`. No security or data-loss issues were found.

## Findings

### CRITICAL

None.

### HIGH

None.

### MEDIUM

- `src/syntagmax/api.py:307-313` — **Problem:** `Session._supports_location` reads and mutates `self._location_support` without holding `self._lock`, even though `Session` documents itself as thread-safe and `_to_view()` is called outside the lock. In addition, `get_extractor_class` is already an O(1) dictionary lookup (`EXTRACTORS[driver]`), so the per-`(driver, record_name)` cache adds stale-value risk (if `extract.EXTRACTORS` is patched on a live `Session`) and unnecessary memory overhead. **Concrete fix:** Remove `self._location_support` and call `bool(get_extractor_class(artifact.driver, artifact.record.name if artifact.record else artifact.driver).LOCATION_SUPPORT)` directly (or guard the cache with `self._lock` and key it solely by `artifact.driver`).
- `src/syntagmax/api.py:66,297` & `src/syntagmax/metamodel.py:477` — **Problem:** `ArtifactView.location` is typed as `dict[str, object] | None` and `Session.metamodel()` / `metamodel_to_dict()` return bare `dict`, giving embedding hosts and static type checkers no structural type safety for the newly exported public schema. **Concrete fix:** Define `TypedDict` types (e.g., `ArtifactLocation` with `file: str`, `start_line: int`, `end_line: int`, and metamodel export `TypedDict`s) and use them on the public annotations.
- `src/syntagmax/extractors/markdown.py:889` — **Problem:** `content_end = start_line + segment.rstrip('\r\n').count('\n')` does not strip a trailing whitespace-only line (e.g., spaces or tabs) at EOF when there is no second newline to trigger the blank-line terminator regex, which can cause `content_end` to point at a visually blank trailing line rather than the last content line. **Concrete fix:** Strip trailing whitespace-only lines when computing `content_end` (e.g., `re.sub(r'(?:\r?\n[ \t]*)+$', '', segment).count('\n')`), or explicitly document in `docs/reference/embedding-api.md` that trailing whitespace-only lines at EOF are included in the range.

### LOW

- `CHANGELOG.md:14-15` — **Problem:** Missing blank line between the new `- Embedding API:` bullet under `### Added` and the `### Changed` heading. **Concrete fix:** Insert a blank line between line 14 and line 15.
- `tests/test_ipynb_extractor.py:92-98` — **Problem:** LF-only lines were added inside a CRLF-terminated file, introducing mixed line endings (flagged by `ruff format --check`). **Concrete fix:** Match the file's line endings (or normalize the file with `ruff format`).
- `src/syntagmax/api.py:68` & `src/syntagmax/metamodel.py:418` — **Problem:** Only one blank line before `@dataclass` (`Diagnostic`) and `# --- Export to a JSON-serializable structure (embedding API) ---` (flagged by `ruff format --check`). **Concrete fix:** Add the missing blank line in both places.
- `docs/reference/embedding-api.md:202` — **Problem:** States that *"Replacing lines `start_line..end_line` replaces exactly the artifact."* For the `text` driver, a `[< ... >]` block can share a line with surrounding source code or comment text, and because columns are not reported, line-range replacement affects the entire line. **Concrete fix:** Add a brief note clarifying that `text` driver ranges are line-granular and may share boundary lines with surrounding source text.
- `tests/test_api_metamodel_location.py:128-135` — **Problem:** `test_metamodel_returns_fresh_dict` only mutates `artifact_types[0]['attributes']` and `schema_version` (while deep nested mutation is tested on `metamodel_to_dict` directly in `tests/test_metamodel_export.py`). **Concrete fix:** Optionally also mutate a nested list (e.g., `TASK.status` `values`) in `test_metamodel_returns_fresh_dict` to verify no aliasing against the shared `IMPLICIT_TASK_METAMODEL` singleton through `Session.metamodel()`.

## Validation Results

| Check | Command | Result |
|-------|---------|--------|
| Type check | Not configured in `pyproject.toml` | N/A |
| Lint | `uv run ruff check src tests` | PASS (`All checks passed!`) |
| Format | `uv run ruff format --check <changed .py files>` | FAIL (6 files would be reformatted; see LOW findings; `markdown.py`, `extractor.py`, and parts of `api.py`/`test_api.py` have pre-existing formatting drift) |
| Tests | `uv run python -m pytest tests -q -p no:cacheprovider` | 1497 passed, 12 failed (all 12 failures are pre-existing in `tests/test_change_baseline.py` due to missing git committer identity on this machine; all new and modified tests pass) |
| Build | Not run (library/doc change, no packaging files modified) | N/A |

## Files Reviewed

- `CHANGELOG.md`
- `docs/reference/embedding-api.md`
- `src/syntagmax/api.py`
- `src/syntagmax/artifact.py`
- `src/syntagmax/extractors/extractor.py`
- `src/syntagmax/extractors/markdown.py`
- `src/syntagmax/extractors/obsidian.py`
- `src/syntagmax/extractors/text.py`
- `src/syntagmax/metamodel.py`
- `tests/test_api.py`
- `tests/test_api_metamodel_location.py`
- `tests/test_ipynb_extractor.py`
- `tests/test_markdown_content_end.py`
- `tests/test_metamodel_export.py`

## Actions Taken (auto)

- No CRITICAL or HIGH findings.
- MEDIUM (thread safety): removed the unlocked `_location_support` cache in `src/syntagmax/api.py`; `get_extractor_class` is a dict lookup.
- LOW: added the CHANGELOG blank line, restored CRLF line endings in `tests/test_ipynb_extractor.py`, added the missing blank lines in `api.py` and `metamodel.py`, documented that `text` driver ranges are line-granular.
- Deferred to `docs/feedback/`: TypedDict types for the public schema; trailing whitespace-only lines at EOF in `content_end`; nested-mutation check through `Session.metamodel()`.
