# Contributing to Syntagmax

Thank you for your interest in Syntagmax, a git-based requirements management system. This guide explains how to set up a development environment, run the tests and the linter, and propose a change.

By contributing, you agree that your contribution is licensed under the project's [MIT License](LICENSE).

## Where to ask and report

All communication happens on GitHub:

- **Bug reports and feature requests:** [open an issue](https://github.com/flyvercity/syntagmax/issues/new/choose). Blank issues are disabled, so pick the "Bug report" or "Feature" template and fill it in.
- **Questions and ideas:** open an issue too. The repository has no separate forum or chat channel.
- **Code changes:** open a pull request (see below).

For a bug, include the exact command you ran, the Syntagmax version (`syntagmax --version`), the relevant part of `.syntagmax/config.toml` and the output you got versus the output you expected. A minimal project that reproduces the problem helps most. The `example/` folder shows what a small project looks like.

## Finding something to work on

To find a task:

1. Browse the [issues labelled `good first issue`](https://github.com/flyvercity/syntagmax/labels/good%20first%20issue). They are small, self-contained and describe how to check the result. Other [open issues](https://github.com/flyvercity/syntagmax/issues) are welcome too.
2. Comment on the issue you would like to take, so that two people do not work on the same thing.
3. For something not yet filed, open an issue first and describe what you plan to change. Do this before any larger change.

Documentation fixes, clearer error messages, examples in `example/` and extra tests are all welcome.

## Setting up a development environment

You need:

- [uv](https://docs.astral.sh/uv/)
- Python 3.13 or newer (`requires-python = ">=3.13"` in `pyproject.toml`; `.python-version` pins `3.13`). `uv` can download a suitable interpreter for you.
- Git. Syntagmax reads revision history through Git, so some tests create temporary Git repositories.

```bash
git clone https://github.com/flyvercity/syntagmax.git
cd syntagmax
uv sync
```

`uv sync` creates `.venv` and installs the project and the `dev` dependency group (pytest, ruff and the build tools). Run the CLI from the checkout with `uv run`:

```bash
uv run syntagmax --help
uv run syntagmax --cwd ./example/obsidian-driver/ analyze --output console
```

The second command analyzes the bundled example project and prints the report. See the README for more demo commands.

## Project layout

- `src/syntagmax/`: the package. The CLI entry point is `src/syntagmax/cli.py`.
- `tests/`: the pytest suite (`test_*.py`).
- `example/`: small demo projects used in the README.
- `docs/reference/`: reference documentation linked from the README. Update these files in place and do not move them to `docs/archive/`.
- `docs/specs/`: specification documents for features. Put a new spec there and do not put a timestamp in its file name.
- `CHANGELOG.md`: user-facing changes, in the [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) format.

## Running the tests

```bash
uv run pytest tests
```

`pytest` is configured with `testpaths = ["tests"]`, so `uv run pytest` works as well. To run one file or one test:

```bash
uv run pytest tests/test_metamodel.py
uv run pytest tests/test_metamodel.py -k some_name
```

Run the full suite before you open a pull request. It must finish with no failures and no warnings. Add or update tests for every behaviour change.

## Code style

Syntagmax uses [ruff](https://docs.astral.sh/ruff/). The settings are in `pyproject.toml`:

- line length of 160 characters;
- target Python 3.13;
- single quotes for strings (`quote-style = "single"`);
- lint rules `E`, `F` and `W`;
- the `example/` folder is excluded.

Run the linter before you push:

```bash
uv run ruff check
```

The command must report no errors in the files you changed. `uv run ruff check src` is clean today. To check formatting of the files you touched:

```bash
uv run ruff format --check path/to/file.py
```

Do not reformat files you did not otherwise change. That keeps diffs reviewable. Many existing files are not yet formatted by `ruff format`, so running `uv run ruff format` on the whole repository would produce a large unrelated diff.

## Localization

User-visible report text is translated with Babel (`en` and `ru` catalogs in `src/syntagmax/resources/locales/`). If you add or change a translatable message, refresh the catalogs with:

```bash
uv run python scripts/update-translations.py
```

and add the translation for each language. See the "Localization" section of the README for how language selection works.

## Versioning and the changelog

The project uses Calendar Versioning in the form `YYYY.M.D` (for example `2026.12.22`). Contributors do not bump the version; maintainers do that when they cut a release.

If your change is visible to users, add a short entry under `## [Unreleased]` in `CHANGELOG.md`, under `Added`, `Changed` or `Fixed`. Describe the effect for the user and keep technical detail short. Call out anything that changes existing behaviour, such as a new non-zero exit code.

## Submitting a pull request

1. Fork the repository and create a branch from `main`.
2. Keep the change focused. One pull request should do one thing.
3. Run `uv run pytest tests` and `uv run ruff check` and make sure they pass.
4. Update the documentation (`README.md`, `docs/reference/`) and `CHANGELOG.md` when behaviour changes.
5. Open the pull request against `main`. Explain what changed and why, and link the issue it resolves (for example `Fixes #123`).

A maintainer reviews every pull request. Expect questions and requests for changes. Please respond on the pull request itself so the discussion stays in one place.

## AI coding assistants

The repository ships configuration for AI coding agents (`AGENTS.md`, `.pin/`, `openwiki/`). If you use an assistant, you are responsible for the result. Read the change, run the tests and the linter yourself, and do not hand-edit the generated pages under `openwiki/`.

## Security issues

Please do not post details of a vulnerability in a public issue, pull request or discussion. Report it privately through [GitHub private vulnerability reporting](https://github.com/flyvercity/syntagmax/security): open the Security tab and choose **Report a vulnerability**. See `SECURITY.md` for what to include and which versions are supported.

## Code of conduct

Be respectful and constructive. Assume good faith, keep feedback about the code and not the person, and help newcomers.
