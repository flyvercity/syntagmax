# SPDX-License-Identifier: MIT

# Author: Boris Resnick
# Created: 2026-03-22
# Description: Syntagmax init command.

import importlib.resources
import shutil
from importlib.resources.abc import Traversable
from pathlib import Path
from typing import Any

from syntagmax.config import ConfigFile, MetricsConfig, ImpactConfig, AiConfig
from syntagmax.errors import DataInputError, ExitCode


def get_desc(field: Any) -> str:
    return field.description or field.title or field.alias or 'No description'


def generate_toml() -> str:
    toml_str: list[str] = []

    # Global ConfigFile
    for name, field in ConfigFile.model_fields.items():
        if name in ['input', 'metrics', 'impact', 'metamodel', 'baseline', 'ai']:
            continue
        desc = get_desc(field)
        default = field.default
        toml_str.append(f'# {desc}')
        if name == 'base':
            toml_str.append(f'{name} = ".."')
        else:
            toml_str.append(f'# {name} = "{default}"')
    toml_str.append('')

    # Input
    toml_str.append('[[input]]')
    toml_str.append('name = "requirements"')
    toml_str.append('dir = "REQ"')
    toml_str.append('driver = "obsidian"')
    toml_str.append('')

    # Metamodel
    toml_str.append('[metamodel]')
    toml_str.append('filename = "project.syntagmax"')
    toml_str.append('')

    # Metrics
    toml_str.append('# [metrics]')
    for name, field in MetricsConfig.model_fields.items():
        desc = get_desc(field)
        default = field.default
        if isinstance(default, str):
            val = f'"{default}"'
        elif isinstance(default, bool):
            val = str(default).lower()
        elif default is None:
            val = '""'
        else:
            val = str(default)
        toml_str.append(f'# {desc}')
        toml_str.append(f'# {name} = {val}')
    toml_str.append('')

    # Impact
    toml_str.append('# [impact]')
    for name, field in ImpactConfig.model_fields.items():
        if name == 'task_atype_map':
            continue
        desc = get_desc(field)
        default = field.default
        if isinstance(default, str):
            val = f'"{default}"'
        elif isinstance(default, bool):
            val = str(default).lower()
        elif default is None:
            val = '""'
        else:
            val = str(default)
        toml_str.append(f'# {desc}')
        toml_str.append(f'# {name} = {val}')
    # Task generation settings
    toml_str.append('# Task generation from impact analysis')
    toml_str.append('# tasks_enabled = false')
    toml_str.append('# tasks_dir = "tasks/"')
    toml_str.append('# tasks_template = ""')
    toml_str.append('# [impact.task_atype_map]')
    toml_str.append('# "SYS/REQ" = "TASK"')
    toml_str.append('')

    # Baseline
    toml_str.append('# [baseline]')
    toml_str.append('# Optional regex pattern that tag names must match')
    toml_str.append('# tag_pattern = "^v\\\\d+\\\\.\\\\d+\\\\.\\\\d+$"')
    toml_str.append('')

    # AI
    toml_str.append('# [ai]')
    for name, field in AiConfig.model_fields.items():
        desc = get_desc(field)
        default = field.default
        if default is None:
            val = '""'
        elif isinstance(default, str):
            val = f'"{default}"'
        else:
            val = str(default)
        toml_str.append(f'# {desc}')
        toml_str.append(f'# {name} = {val}')
    toml_str.append('')

    return '\n'.join(toml_str)


METAMODEL_CONTENT = """artifact REQ:
    id is string
    attribute contents is mandatory string
"""

EXAMPLE_ARTIFACT_FILENAME = 'REQ-001.md'

EXAMPLE_ARTIFACT_CONTENT = """# REQ-001: Example

[REQ]
This is an example requirement. Replace it with your own.
[id] REQ-001
"""


def init_project(cwd: str | None = None) -> None:
    base_dir = Path(cwd) if cwd else Path.cwd()
    syntagmax_dir = base_dir / '.syntagmax'

    if not syntagmax_dir.exists():
        syntagmax_dir.mkdir(parents=True)

    config_file = syntagmax_dir / 'config.toml'
    with open(config_file, 'w', encoding='utf-8') as f:
        f.write(generate_toml())

    metamodel_file = syntagmax_dir / 'project.syntagmax'
    with open(metamodel_file, 'w', encoding='utf-8') as f:
        f.write(METAMODEL_CONTENT)

    # outputs/ is the default output_path; change report needs worktrees/ ignored
    gitignore_file = syntagmax_dir / '.gitignore'
    with open(gitignore_file, 'w', encoding='utf-8') as f:
        f.write('outputs/\nworktrees/\n')

    req_dir = base_dir / 'REQ'
    req_dir.mkdir(exist_ok=True)
    example_file = req_dir / EXAMPLE_ARTIFACT_FILENAME
    if not any(req_dir.iterdir()):
        example_file.write_text(EXAMPLE_ARTIFACT_CONTENT, encoding='utf-8')


class ExampleInitError(DataInputError):
    """Raised when the demo project cannot be written."""


EXAMPLE_EXCLUDED_NAMES = {'__pycache__', '.pytest_cache'}
EXAMPLE_EXCLUDED_UNDER_SYNTAGMAX = {'outputs', 'worktrees'}


def get_example_root() -> Traversable | None:
    """Locate the quick-start example: packaged resource first, then the repository checkout."""
    packaged = importlib.resources.files('syntagmax.resources') / 'example' / 'obsidian-driver'
    if packaged.is_dir():
        return packaged

    checkout = Path(__file__).resolve().parents[2] / 'example' / 'obsidian-driver'
    if checkout.is_dir():
        return checkout

    return None


def _is_excluded(name: str, parent_is_syntagmax: bool) -> bool:
    if name in EXAMPLE_EXCLUDED_NAMES or name.endswith('.pyc'):
        return True

    return parent_is_syntagmax and name in EXAMPLE_EXCLUDED_UNDER_SYNTAGMAX


def _copy_tree(source: Traversable, target: Path, created: list[Path]) -> None:
    for entry in source.iterdir():
        if _is_excluded(entry.name, source.name == '.syntagmax'):
            continue

        destination = target / entry.name

        if entry.is_dir():
            destination.mkdir()
            created.append(destination)
            _copy_tree(entry, destination, created)
        else:
            destination.write_bytes(entry.read_bytes())
            created.append(destination)


def init_example(cwd: str | None = None) -> Path:
    """Write the obsidian-driver demo project into an empty (or missing) directory."""
    target = Path(cwd) if cwd else Path.cwd()

    if target.exists() and not target.is_dir():
        raise ExampleInitError(f'{target} exists and is not a directory.')

    if target.is_dir() and any(target.iterdir()):
        raise ExampleInitError(
            f'{target} is not empty. The example can only be written into an empty directory: '
            'create and enter a new empty directory, or pass an existing empty one with --cwd.'
        )

    source = get_example_root()

    if source is None:
        raise ExampleInitError(
            'The packaged example project is missing; the Syntagmax installation looks incomplete.',
            exit_code=int(ExitCode.INTERNAL_ERROR),
        )

    created: list[Path] = []

    if not target.exists():
        target.mkdir(parents=True)
        created.append(target)

    try:
        _copy_tree(source, target, created)
    except Exception:
        for path in reversed(created):
            if path.is_dir():
                shutil.rmtree(path, ignore_errors=True)
            else:
                path.unlink(missing_ok=True)

        raise

    return target
