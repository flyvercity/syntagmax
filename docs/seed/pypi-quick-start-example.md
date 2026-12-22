---
generated-by: "Gate Input"
source: https://github.com/flyvercity/syntagmax/issues/192
source-target: github-issue
generated-at: 2026-12-22T12:00:00Z
draft: true
consumed: false
consumed-at:
---

# Seed: Quick-Start Example for PyPI Installs

## Intent
A user who runs `pip install syntagmax` should be able to get a working example project in a few minutes, without cloning the repository. Today the examples in `example/` are not shipped with the package, and the README quick start only describes a development workflow (`uv run ... --cwd ./example/obsidian-driver/`). The `syntagmax init` command creates an empty project, so `analyze` passes but there is nothing to trace or compare.

## Interface & Configuration
The delivery mechanism is **not decided** and is left for planning. Candidates from the issue:

1. A command that writes a demo project, for example `syntagmax init --example`.
2. Ship the `obsidian-driver` example inside the installed package and document where it ends up.
3. Keep examples in the repository and document a one-folder download (for example a release asset zip).

Whichever is chosen must be a single documented command or download.

## Expected Behaviour & Examples
- After a PyPI install, one documented step yields a working copy of the `obsidian-driver` example (the reference demo).
- On that copy, these run successfully: `analyze --render-tree`, `trace --child REQ --parent SYS`, and `change report` (about 2 seconds each in the reporter's environment).
- The README quick start is rewritten around this path, including `pip install syntagmax`.
- Existing behaviour of `syntagmax init` without any new option is unchanged (empty project).

## Constraints
- Works from a clean virtual environment on Windows, Linux and macOS with the supported Python versions (reporter used 2026.12.22 from PyPI, Windows 11, Python 3.14.2).
- The demo must not depend on a repository checkout.
- The demo should not include generated or cache artifacts (for example `__pycache__`).

## Follow-up Tasks
- Update README quick start (PyPI install path first, development workflow second).
- Add a test that the demo project is obtainable and passes `analyze`, `trace` and `change report`.
- Verify the built wheel contains whatever the chosen mechanism requires.
