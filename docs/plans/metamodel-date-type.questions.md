---
generated-by: "Plan Spec"
spec: docs/specs/metamodel-date-type.md
generated-at: 2026-11-28T13:10:00Z
status: resolved
round: 1
---

# Plan Questionnaire: `date` Attribute Type in the Metamodel

- **Seed(s)**: `docs/seed/metamodel-date-type.md`
- **Refining notes**: None

Grounding: types are declared in `metamodel.lark` (`type` rule: string, integer, boolean, reference, enum) and transformed in `metamodel.py` (`type_*` methods). Values are checked in `analyse.py::_check_type`. `python-dateutil` is not currently declared in `pyproject.toml`. Answers already given: validation only, accept what `dateutil.parse` accepts.

## Round 1 — 2026-11-28

### Q1: Grammar keyword and syntax
- **Why it matters**: Defines the metamodel DSL surface.
- **Recommended default**: Keyword `date`, used like the other types: `attribute due is mandatory date`. No parameters.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q1 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q1 -->

### Q2: Strictness of `dateutil.parse`
- **Why it matters**: `dateutil.parse` is very lenient. It accepts `"May"`, `"10"`, `"12:30"`, `"next"`-like fragments, and ambiguous `01/02/2026`. The seed says `YYYY-MM-DD`, optionally with time.
- **Recommended default**: Use `dateutil.parser.isoparse` (ISO-8601 only, still allows an optional time) as the validator instead of the lenient `parse`. If you really want the lenient behaviour, say so.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q2 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q2 -->

### Q3: YAML-native dates
- **Why it matters**: YAML parses unquoted `2026-11-28` into a `datetime.date` object, not a string. Validation must accept already-parsed `date`/`datetime` values as well as strings.
- **Recommended default**: Accept `date`, `datetime` and strings that parse.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q3 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q3 -->

### Q4: Dependency
- **Why it matters**: `python-dateutil` must become a declared runtime dependency (and be included in the MSI build).
- **Recommended default**: Add `python-dateutil` to `pyproject.toml` with a pinned/bounded version.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q4 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q4 -->

### Q5: Other places that enumerate types
- **Why it matters**: Types may also be listed in the JSON schema command (`schema`), the MCP server, the Notepad++ syntax file, README/docs, and the metamodel reference.
- **Recommended default**: Update every place that lists the types, found by searching for `enum`/`integer` handling, and add `date` there.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q5 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q5 -->

### Q6: Error message and localization
- **Why it matters**: The project localizes messages (`en`, `ru`); a new message needs both translations.
- **Recommended default**: `Attribute '{attr_name}' value '{val}' is not a valid date`, with a Russian translation added to the catalog.
- **Status**: `default-applied`
- **Answer**:
    <!-- USER_INPUT_START:Q6 -->
    [REPLACE THIS TEXT WITH YOUR ANSWER / PREFERENCE]
    <!-- USER_INPUT_END:Q6 -->

## Assumptions (applied if questions are left at their defaults)
- Q1: `date` keyword, no parameters.
- Q2: ISO-8601 validation via `isoparse`.
- Q3: native `date`/`datetime` values are valid.
- Q4: `python-dateutil` added as a dependency.
- Q5: all type lists and docs updated.
- Q6: new localized error message in en and ru.
