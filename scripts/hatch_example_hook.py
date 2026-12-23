"""Hatchling build hook: package the quick-start example into the wheel.

Maps ``example/obsidian-driver`` to ``syntagmax/resources/example/obsidian-driver``
file by file, skipping generated or cache content (nested ``.gitignore`` files are
not honoured by hatchling's directory-level ``force-include``).
"""

from __future__ import annotations

import pathlib

from hatchling.builders.hooks.plugin.interface import BuildHookInterface

SOURCE = pathlib.PurePosixPath('example/obsidian-driver')
TARGET = pathlib.PurePosixPath('syntagmax/resources/example/obsidian-driver')
EXCLUDED_DIRS = {'__pycache__', '.pytest_cache', 'outputs', 'worktrees'}
EXCLUDED_SUFFIXES = {'.pyc'}


def example_files(root: pathlib.Path) -> dict[str, str]:
    """Return a mapping of source path to wheel path for every packaged example file."""
    base = root / SOURCE
    mapping: dict[str, str] = {}
    for path in sorted(base.rglob('*')):
        if not path.is_file():
            continue
        rel = path.relative_to(base)
        if EXCLUDED_DIRS.intersection(rel.parts[:-1]) or path.suffix in EXCLUDED_SUFFIXES:
            continue
        mapping[str(path)] = str(TARGET / pathlib.PurePosixPath(*rel.parts))
    return mapping


class ExampleBuildHook(BuildHookInterface):
    PLUGIN_NAME = 'custom'

    def initialize(self, version: str, build_data: dict) -> None:
        build_data['force_include'].update(example_files(pathlib.Path(self.root)))
