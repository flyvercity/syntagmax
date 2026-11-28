# SPDX-License-Identifier: MIT

# Author: Boris Resnick
# Created: 2026-11-28
# Description: Helpers for machine-readable (JSON) report output.

import json
import sys
from dataclasses import asdict, is_dataclass
from datetime import date, datetime
from enum import Enum
from pathlib import Path, PurePath
from typing import Any

SCHEMA_VERSION = 1

SCHEMAS_DIR = Path(__file__).parent / 'resources' / 'schemas'


def is_json(obj: Any) -> bool:
    """Whether the global --json flag is set in the CLI parameters."""
    return bool(obj.get('json_output')) if obj else False


def to_jsonable(value: Any) -> Any:
    """Normalize a value into JSON-native primitives."""
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, Enum):
        return to_jsonable(value.value)
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, PurePath):
        return value.as_posix()
    if is_dataclass(value) and not isinstance(value, type):
        return to_jsonable(asdict(value))
    if isinstance(value, dict):
        return {str(k): to_jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, set, frozenset)):
        return [to_jsonable(v) for v in value]
    return str(value)


def envelope(command: str, **data: Any) -> dict[str, Any]:
    """Build the common top-level report object."""
    return {'schema_version': SCHEMA_VERSION, 'command': command, **data}


def dumps(doc: Any) -> str:
    return json.dumps(to_jsonable(doc), indent=2, ensure_ascii=False) + '\n'


def json_name(path: str) -> str:
    """Return `path` with its extension replaced by `.json` (appended when there is none)."""
    p = Path(path)
    return str(p.with_suffix('.json'))


def emit(doc: Any, output: str) -> None:
    """Write the JSON document to stdout (`output == 'console'`) or to a UTF-8 file."""
    text = dumps(doc)
    if output == 'console':
        sys.stdout.write(text)
        sys.stdout.flush()
        return

    out = Path(output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding='utf-8')


def load_schema(name: str) -> dict[str, Any]:
    """Load a shipped report JSON Schema (`resources/schemas/<name>.schema.json`)."""
    return json.loads((SCHEMAS_DIR / f'{name}.schema.json').read_text(encoding='utf-8'))
