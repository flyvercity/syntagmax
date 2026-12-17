# Gating Feedback Report: PR #186 Description

## 1. Metadata
- **Source File**: `docs/drafts/pr-186-description.md` (snapshot of the PR description, https://github.com/flyvercity/syntagmax/pull/186)
- **Date**: `2026-11-28`
- **Git Reference**: `multiple-vg-issues` @ `3bacc8d`
- **Triage Status**: `ACCEPTED`

---

## 2. Critical Blockers
None. The description is terse, but each bullet has extractable intent. It bundles five independent capabilities, so it was split into five seeds.

---

## 3. What Was Extracted

### Requirements Summary
- **Functional**:
  - NBSP found only in text must not block attribute operations.
  - The simple-markdown driver gains edit support.
  - A global `--json` flag produces JSON reports for change and tracing.
  - `analyze` returns a non-zero exit code on errors.
  - The metamodel gains a `date` type (`YYYY-MM-DD`, optionally with time).
- **Non-Functional**: Backward compatibility for existing metamodels and default (Markdown) output.

### Extracted Seed Specs
- [`docs/seed/nbsp-in-text-not-blocking-attr-ops.md`](../seed/nbsp-in-text-not-blocking-attr-ops.md): NBSP in text only no longer blocks attribute operations.
- [`docs/seed/simple-markdown-edit.md`](../seed/simple-markdown-edit.md): Edit support for the simple-markdown driver.
- [`docs/seed/json-output-flag.md`](../seed/json-output-flag.md): Global `--json` flag for change and tracing reports.
- [`docs/seed/analyze-exit-code.md`](../seed/analyze-exit-code.md): Non-zero exit code from `analyze` on errors.
- [`docs/seed/metamodel-date-type.md`](../seed/metamodel-date-type.md): `date` attribute type.

---

## 4. Feedback & Clarifications Required

1. **NBSP in text**: Should an NBSP in text still produce a warning, or be silently accepted? Today `extractors/markdown.py` turns any NBSP in a requirement segment into an `ErrorBlock`. Should that error stay for non-edit commands like `analyze`?

> NBSP in arfifacts' contents are shall be warnings, not errors, for all commands.

2. **Simple-markdown edit scope**: Which editing commands need to work (attribute add/del/replace, renumber, both)? Is there an existing seed (`simple-markdown-driver.seed.md`) that this should extend instead?

> The same capabilites as for Obsidian driver

3. **`--json` scope**: Which commands besides change and tracing should honor it? What should commands without a JSON report do: ignore the flag or fail? Is there an existing JSON schema you expect (e.g. for VG's tooling)?

With this flag, all caomand that generate markdowns shall generate JSON. You can choose and documents the schemas.

4. **`analyze` exit code**: Do warnings count as errors? Should specific exit codes distinguish error kinds, or is any non-zero value fine?

> Only if ``--warnings-as-errors` is given.

5. **`date` type format**: For the optional time, which forms are allowed (`T` or space separator, seconds, timezone)? Is a date-only value always valid? Should dates support comparisons or conditions in the metamodel, or only validation?

> valudation only, as `dateutil.parse` supports.

6. **Language**: Two bullets were written in Russian. I translated them as "analyze returns a non-zero exit code if errors are found" and "date type (YYYY-MM-DD, optionally with time) in the metamodel". Please confirm that is what you meant.

> Yes

---

### Resolution (2026-11-28)
All six answers were folded into the seeds:
1. NBSP in contents is a warning for all commands → `nbsp-in-text-not-blocking-attr-ops.md`.
2. Simple-markdown edit has parity with the Obsidian driver → `simple-markdown-edit.md`.
3. `--json` applies to all Markdown-generating commands; schemas chosen and documented in planning → `json-output-flag.md`.
4. Exit code is non-zero on errors; warnings count only with `--warnings-as-errors` (already a global flag) → `analyze-exit-code.md`.
5. `date` is validation-only, using `dateutil.parse` → `metamodel-date-type.md`.
6. Translations confirmed.

---

## 5. What Was Discarded

### Foreign Assumptions
- None. The input contains no architecture or framework assumptions.

### Implementation Details
- None. The input contains no code or task breakdowns.
