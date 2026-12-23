# Security Policy

## Supported versions

Syntagmax uses Calendar Versioning (`YYYY.M.D`, for example `2026.12.22`). Security fixes are released only for the latest published release. Please upgrade to the latest version before reporting, and check that the problem still reproduces.

| Version | Supported |
| --- | --- |
| Latest release (see [Releases](https://github.com/flyvercity/syntagmax/releases)) | Yes |
| Any earlier release | No |

## Reporting a vulnerability

Please do not report security vulnerabilities in public issues, pull requests or discussions.

Use GitHub private vulnerability reporting instead:

1. Open the [Security tab](https://github.com/flyvercity/syntagmax/security) of this repository.
2. Choose **Report a vulnerability** and describe the problem.

Please include:

- the affected version (`syntagmax --version` or the package version);
- a description of the problem and its impact;
- steps to reproduce, ideally with a minimal project or input file;
- any known workaround.

## What to expect

- We will acknowledge your report in the private advisory, tell you whether we consider it a vulnerability and keep you informed about the fix.
- After a fix is released, we will credit you in the release notes if you wish.

Please give us a reasonable time to fix the problem before you disclose it publicly.

## Scope

Syntagmax is a command-line tool that reads and analyzes project files on your machine. Reports about the tool itself (for example, unsafe handling of input files, path traversal, or execution of unintended code) are in scope. Weaknesses in third-party dependencies should be reported to their maintainers, unless Syntagmax uses them in a way that makes the problem exploitable.
