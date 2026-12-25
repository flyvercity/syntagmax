---
draft: false
consumed: true
consumed-at: 2026-12-25T10:59:59+02:00
---

# Feature request: machine-readable metamodel and artifact location in syntagmax.api

For: flyvercity/syntagmax. Status: draft.

## Summary

Add two capabilities to syntagmax.api so that external clients (an Obsidian plugin with forms, reqviewer and similar tools) do not have to parse project.syntagmax themselves or read Syntagmax internals:

1. metamodel() returns the project metamodel as a JSON-serializable dictionary.
2. The results of get and query include each artifact's location in its source: file, start and end line (and columns), when the driver knows them.

## Problem

Clients that build forms from the metamodel need artifact types, their attributes, value types, mandatory flags, allowed values and reference rules. There is no public way to get this today.

When reqviewer tried to read type values through the API, it found that the API needs a temporary folder with two files and reads the global config. Its developers therefore read config.toml directly. This workaround duplicates Syntagmax logic and will drift when the format changes.

An editor that replaces an artifact block with a widget must know which lines of the file belong to the artifact. Without the location, the client has to guess the boundaries from the driver's file format.

## Proposal

### 1. Session.metamodel()

Returns, for example:

```json
{
  "schema_version": 1,
  "artifact_types": [
    {
      "atype": "REQ",
      "name": "Requirement",
      "attributes": [
        {"name": "contents", "type": "string", "mandatory": true, "builtin": true},
        {"name": "status", "type": "enum", "values": ["draft", "approved"], "mandatory": false}
      ],
      "parent": {"atype": "SYS", "relation": "reference"}
    }
  ]
}
```

Requirements:

- Read-only, no side effects, stable format with a version number (schema_version).
- Attributes are listed in the order they appear in project.syntagmax.
- Each attribute states its value type, whether it is mandatory, and its constraints (enumeration, range) when the rules define them.
- Each artifact type states its parent and the kind of relation, and its marker, if it has one.
- id and contents are described like the other attributes and flagged as built in.

### 2. Artifact location

Add an optional location field to the results of get, query and search:

```json
{"file": "reqs/auth.md", "start_line": 12, "end_line": 24}
```

If a driver cannot determine the location, the field is null, and capabilities reports this.

## Rationale

- Single source of truth. Forms, reports and other clients see the same metamodel as the CLI, and differ from it only if Syntagmax itself has a bug.
- Less brittle client code. Clients no longer need to parse the DSL or read internal structures.
- Small effort. The metamodel is already in memory once a project is opened, so it only needs to be serialized. The obsidian driver's parser already computes artifact positions while parsing.
- No impact on existing users. The new calls and the optional field do not change current behavior.

## Acceptance criteria

1. On the example project, metamodel() returns JSON that passes json.dumps and contains every declared type and attribute.
2. Value types, mandatory flags and enumerations in the output match project.syntagmax on the test samples.
3. For an artifact in a file that contains several artifacts, get returns the correct line range.
4. For a driver without location support, location is null, and capabilities says so.
5. docs/reference/embedding-api.md documents both additions.
6. Tests cover both behaviors.

## Out of scope

Writing the metamodel through the API, changing the project.syntagmax format, and location support for all drivers at once.

## Alternatives considered

- The client parses project.syntagmax itself. This duplicates logic and breaks when the DSL changes.
- The client reads Syntagmax internals. There is no stability guarantee.
- The client derives the location from the driver's file format. This works, but it is brittle and repeats parser code.
