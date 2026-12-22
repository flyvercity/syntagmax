# Session: quickstart-example
**Started**: 2026-12-22 12:00
**Status**: Active

## Objective
- Turn GitHub issue #192 (quick-start example for PyPI installs) into a released seed, then a spec, tasks and implementation via the SDD-lite pipeline.

## Environment
- Shell: PowerShell on Windows
- Build: `uv build`
- Test: `uv run pytest`
- Running processes: none

## Key Changes
- Ran `Gate Input` on https://github.com/flyvercity/syntagmax/issues/192 (fetched with `gh issue view 192 --repo flyvercity/syntagmax --json number,title,body,author,labels,state,comments`).
- Created seed `docs/seed/pypi-quick-start-example.md` (`draft: true`, `consumed: false`). Delivery mechanism left open (init --example / package data / release zip).
- Created feedback report `docs/seed-feedback/issue-192-feedback.md` (status ACCEPTED, 5 questions for the author).
- Nothing committed. Build/test commands above were not run in this session.

## Blockers / Open Questions
- Delivery option undecided (see feedback report, question 1).
- Which examples to ship, target-folder behavior, bundled outputs, and platform scope are open (feedback questions 2-5).
- Wheel contents claim from the issue (`[tool.hatch.build.targets.wheel] packages = ["src/syntagmax"]`) not yet verified against `pyproject.toml`.

## Immediate Next Step
- Review the seed, answer the feedback questions, set `draft: false` in `docs/seed/pypi-quick-start-example.md`, then run `Plan Spec docs/seed/pypi-quick-start-example.md`.

## Log
- 2026-12-22 12:00: Session captured from ongoing CLI session.
