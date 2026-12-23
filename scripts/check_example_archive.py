# SPDX-License-Identifier: MIT

# Description: Verify that built wheel/sdist archives contain the packaged quick-start example.

import sys
import tarfile
import zipfile
from pathlib import Path

WHEEL_PREFIX = 'syntagmax/resources/example/obsidian-driver/'
SDIST_MARKER = 'example/obsidian-driver/REQ/REQ-001.md'
FORBIDDEN = ('.pyc', '__pycache__', '.pytest_cache', '/outputs/', '/worktrees/')


def wheel_problems(wheel: Path) -> tuple[list[str], int]:
    """Return (offending entries, number of REQ/ entries) for a wheel."""
    names = [n for n in zipfile.ZipFile(wheel).namelist() if n.startswith(WHEEL_PREFIX)]
    offending = [n for n in names if any(f in n for f in FORBIDDEN)]
    req_count = sum(1 for n in names if n.startswith(WHEEL_PREFIX + 'REQ/'))
    return offending, req_count


def sdist_has_example(sdist: Path) -> bool:
    with tarfile.open(sdist) as tf:
        return any(m.name.endswith(SDIST_MARKER) for m in tf.getmembers())


def newest(directory: Path, pattern: str) -> Path:
    return max(directory.glob(pattern), key=lambda p: p.stat().st_mtime)


def main(dist: str = 'dist') -> int:
    dist_dir = Path(dist)
    offending, req_count = wheel_problems(newest(dist_dir, '*.whl'))
    sdist_ok = sdist_has_example(newest(dist_dir, '*.tar.gz'))
    print(f'offending wheel entries: {offending}')
    print(f'wheel REQ entries: {req_count}')
    print(f'sdist contains example: {sdist_ok}')
    return 0 if not offending and req_count > 0 and sdist_ok else 1


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:]))
