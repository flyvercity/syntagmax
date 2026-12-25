---
generated-by: "Split Tasks"
source: docs/specs/metamodel-and-artifact-location.md
generated-at: 2026-12-25T11:30:00+02:00
inputs-ready: false
completed: false
status: not-started
---

# Task 05: Documentation, changelog and full checks

- [ ] **Completion**
- **Source spec**: `docs/specs/metamodel-and-artifact-location.md`
- **Depends on**: `task-02-session-metamodel.md`, `task-04-location-view-capabilities.md`
- **Blocks**: `None`
- **Parallelism**: `Run sequentially (final integration)`

## Objective
Document both features, record the change, and run the repository checks.

## Scope & Traceability
- **Requirements / acceptance criteria**: R17, R18; seed criterion 5.
- **Testing & risk strategy items**: contract-change communication (capabilities); client-facing clarity (critique P1, P3, P5 recommendations).
- **Out of scope**: version bump; editing `openwiki/`; moving anything under `docs/reference/`.

## Implementation Guidance
- **Files to create or modify**:
  - `docs/reference/embedding-api.md`: add `metamodel()` to the Read methods table; add a `## Metamodel` section with the normative schema (top-level keys, artifact type keys, attribute keys, `rules`, `parents`, `marker`, omitted optional keys, `schema_version` evolution rule, not-emitted items: `name`, ranges), one JSON example, a note that `mandatory: true` may be conditional when `rules` is present, that `to_parent: true` means the attribute references a parent while target types come from `parents`, and the `id` `schema` placeholders (`{atype}`, `{num[:N]}`); add `location` to the `ArtifactView` table and a `### Artifact location` subsection (shape, inclusive 1-based lines, `None` cases, driver table obsidian/text yes, others no); extend `### Capability model` with the `'location'` token and update the capability table; add `body` row if absent.
  - `CHANGELOG.md`: under `## [Unreleased]` / `### Added`, one bullet for `Session.metamodel()` and `ArtifactView.location`, noting that `capabilities()` now includes `'location'`. Edit with a targeted replacement; do not rewrite the file (it contains mojibake).
- **Constraints**: never move `docs/reference/*` to the archive.

## Verification Requirements
- **Automated tests**: none new. Run `uv run ruff check src tests` and `uv run pytest tests -q`.
- **Manual / integration checks**: run the doc's Python snippets against `example/obsidian-driver`; confirm the documented JSON example keys match real output.
- **Risk coverage**: documentation of the capability contract change.
- **Demo command**: `uv run ruff check src tests; uv run pytest tests -q`
- **Expected result**: ruff reports no errors; pytest passes with no new warnings.

## Handoff Notes
Finalize reuses the doc changes; deferred recommendations from the critique go to `docs/feedback/`.
