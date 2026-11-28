# SPDX-License-Identifier: MIT
# Description: Shared helpers for the --json output tests.

import json
from pathlib import Path

import jsonschema

from syntagmax import json_output as jo


def validate(doc: dict, schema_name: str) -> None:
    """Validate a JSON document against a shipped report schema."""
    schema = jo.load_schema(schema_name)
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(doc, schema, cls=jsonschema.Draft202012Validator)


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding='utf-8'))


def make_project(tmp_path: Path, ref: str | None, content: str = 'Hello') -> Path:
    """Create a small obsidian project. `ref` is the optional reference attribute value (None = absent)."""
    syntagmax_dir = tmp_path / '.syntagmax'
    syntagmax_dir.mkdir()
    (syntagmax_dir / 'config.toml').write_text(
        'base = ".."\n\n[[input]]\nname = "reqs"\ndir = "reqs"\ndriver = "obsidian"\n\n[metamodel]\nfilename = "project.syntagmax"\n',
        encoding='utf-8',
    )
    (syntagmax_dir / 'project.syntagmax').write_text(
        'artifact REQ:\n    id is string\n    attribute contents is mandatory string\n    attribute ref is optional reference\n',
        encoding='utf-8',
    )
    reqs = tmp_path / 'reqs'
    reqs.mkdir()
    body = f'[REQ]\n{content}\n[id] REQ-1\n'
    if ref is not None:
        body += f'```yaml\nattrs:\n  ref: {ref}\n```\n'
    (reqs / 'a.md').write_text(body, encoding='utf-8')
    return tmp_path
