---
name: release
description: Prepare, publish and announce a new Syntagmax release. Bumps the CalVer version, updates the CHANGELOG and landing page, tags and pushes after user confirmation, waits for the PyPI release and announces it in the Syntagmax Telegram channel. Use when the user asks to release, cut a release, publish a new version or announce a release.
compatibility: "Requires git, the `gh` CLI, and the `telegram-cli` CLI with the `TELEGRAM_BOT_TOKEN` environment variable (scartill_bot)."
---

# Release Syntagmax

## Preconditions

- If not on the `main` branch, abort.
- The working tree must be clean and level with `origin/main` (pull first).

## Steps

1. Bump the version.
2. Amend the CHANGELOG.
3. Update the landing page contents.
4. Present the commands for the next steps (commit, annotated tag, push) to the user. Do not execute them without the user's confirmation.
5. After the push, wait for the PyPI release.
6. Announce the release in the Syntagmax Telegram channel.

## Versioning

- The version uses CalVer `YYYY.M.D` without zero padding, e.g. `2026.12.17`, `2026.1.5`.
- Update `version` in `pyproject.toml`.
- Update the `syntagmax` package entry in `uv.lock` with a targeted edit of that single `version` line. Do not rewrite the whole file: re-saving it can change line endings, and `uv lock` may touch unrelated lines.
- The git tag is `YYYY.MM.DD`, zero-padded and without a `v` prefix, e.g. `2026.01.01`. Note that the tag format differs from the package version.

## Changelog Generation

- Move the `[Unreleased]` content into a new `## [<version>] - <YYYY-MM-DD>` section and leave an empty `## [Unreleased]` above it.
- Keep the changelog product-oriented and avoid too much technical detail.
- Call out breaking or behavior-changing items explicitly, e.g. a new non-zero exit code that can fail existing CI jobs.

## Landing Page Update

- The landing page is `landing/index.html`. Its Markdown "For Agents" view is `landing/public/syntagmax.md`. Keep the two in sync.
- Consider updating the landing page to reflect new features, but keep it concise and avoid bloating. Ask if unsure.
- Do not edit `landing/dist/`, which is a git-ignored build output.

## Commit, Tag and Push

Present these commands, then run them only after the user confirms:

```powershell
git add CHANGELOG.md pyproject.toml uv.lock landing/index.html landing/public/syntagmax.md
git commit -m "Release <version>"
git tag -a <tag> -m "Release <version>: <short feature summary>"
git push origin main
git push origin <tag>
```

There is no need to use `uv build` or `uv publish`. Pushing the tag triggers the GitHub Actions workflows `publish.yml` (PyPI) and `build-msi.yml` (Windows MSI installer).

## Waiting for PyPI

- Watch the workflows: `gh run list --limit 5` (or `gh run watch <run-id>`).
- Confirm that PyPI serves the new version before announcing:

```powershell
(Invoke-RestMethod https://pypi.org/pypi/syntagmax/json).info.version
```

- If the publish workflow fails, report it to the user and do not announce.
- Report the status of the MSI build as well. It may still be running when PyPI is ready.

## Announcement

Announce in the Syntagmax Telegram channel with `telegram-cli`, using `scartill_bot`.

- Do not use the `scartill` CLI for announcements. It feeds the bot's agent, which rewrites the text into its own reply (e.g. starting with "Noted") instead of posting the announcement verbatim.
- Chat ID: `-1003885586202` (the "Syntagmax" channel).
- Token: the `TELEGRAM_BOT_TOKEN` environment variable (scartill_bot). Never echo the token.
- Use `--format no` (plain text). Telegram legacy Markdown often fails on special characters.
- The user has pre-approved announcements: send the draft without asking for approval, and show the sent text in the final report.
- Set UTF-8 console encoding before piping, so emoji and bullets survive:

```powershell
[Console]::OutputEncoding = [Text.Encoding]::UTF8; $OutputEncoding = New-Object Text.UTF8Encoding $false
$msg = @"
<announcement text>
"@
$msg | telegram-cli --bot-token $env:TELEGRAM_BOT_TOKEN "--chat-id=-1003885586202" --format no -s
```

The bot API cannot read the post back, so ask the user to check how it renders.

### Announcement Template

Write for users, not developers: lead with benefits, keep each bullet to one line, and skip internal details.

```
🚀 Syntagmax <version> is released

Upgrade: uv tool install -U syntagmax

✨ New
• <Feature>: <what it gives the user>
• ...

🔧 Improvements and fixes
• <user-visible improvement or fix>
• ...

⚠️ Note for <affected users>
<breaking or behavior change and its consequence>

Changelog: https://github.com/flyvercity/syntagmax/blob/main/CHANGELOG.md
PyPI: https://pypi.org/project/syntagmax/<version>/
```

Omit the ⚠️ section when there are no breaking or behavior changes.
