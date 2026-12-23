---
generated-by: "Gate Input"
source: https://github.com/flyvercity/syntagmax/issues/192
source-target: github-issue
generated-at: 2026-12-22T12:00:00Z
draft: false
consumed: true
consumed-at: 2026-12-23T08:30:00+02:00
---

# Seed: Quick-Start Example for PyPI Installs

## Intent
A user who runs `pip install syntagmax` should be able to get a working example project in a few minutes, without cloning the repository. Today the examples in `example/` are not shipped with the package, and the README quick start only describes a development workflow (`uv run ... --cwd ./example/obsidian-driver/`). The `syntagmax init` command creates an empty project, so `analyze` passes but there is nothing to trace or compare.

## Interface & Configuration
Decided by the issue author (comment of 2026-12-22): **`syntagmax init --example`**, a command that writes a demo project from example files packaged as resources.

- The example is `obsidian-driver` only.
- The demo is written into the same directory `init` targets today (the current directory, or the one given by `--cwd`).
- If the target directory is not empty, `init --example` refuses (decided by the user, 2026-12-22) and writes nothing.

## Expected Behaviour & Examples
- After a PyPI install, `syntagmax init --example` yields a working copy of the `obsidian-driver` example.
- The demo ships with its pre-generated `.syntagmax/outputs/report.md` and `.syntagmax/tasks/*`.
- On that copy, these run successfully: `analyze --render-tree`, `trace --child REQ --parent SYS`, and `change report` (about 2 seconds each in the reporter's environment).
- The README quick start is rewritten around this path, including `pip install syntagmax`.
- `syntagmax init` without `--example` is unchanged (empty project).

## Constraints
- The demo must not depend on a repository checkout.
- Works from a clean virtual environment. Verified on Windows 11 with Python 3.14.2 (syntagmax 2026.12.22 from PyPI); Linux and macOS testing is planned by the author and is not a precondition for this seed.
- The demo should not include cache artifacts (for example `__pycache__`).

## Follow-up Tasks
- Update README quick start (PyPI install path first, development workflow second).
- Add a test that `init --example` produces a project that passes `analyze`, `trace` and `change report`.
- Verify the built wheel contains the packaged example resources.
