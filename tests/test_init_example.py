# SPDX-License-Identifier: MIT
# Description: Tests for `syntagmax init --example` (quick-start demo project).

import os
import shutil
import subprocess
import sys
import venv
from pathlib import Path

import pytest
from click.testing import CliRunner

from syntagmax import init_cmd
from syntagmax.cli import rms
from syntagmax.init_cmd import ExampleInitError, get_example_root, init_example

REPO_ROOT = Path(__file__).resolve().parents[1]
CLI = [sys.executable, '-c', 'from syntagmax.cli import main; main()']

EXPECTED_FILES = [
    'REQ/REQ-001.md',
    'SYS/SYS-001.md',
    'SYS/diagram.png',
    'SYS/diagram.png.stmx',
    'src/telemetry.py',
    '.syntagmax/config.toml',
    '.syntagmax/project.syntagmax',
    '.syntagmax/publish.toml',
    '.syntagmax/.gitignore',
]
FORBIDDEN_NAMES = {'outputs', 'worktrees', '.pytest_cache', '__pycache__'}


def _invoke(*args: str):
    return CliRunner().invoke(rms, list(args), env={'SYNTAGMAX_HOME': str(Path(os.environ.get('TEMP', '.')) / '_smx_fake_home')})


def _run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=300)


def _assert_clean_tree(root: Path) -> None:
    for path in root.rglob('*'):
        assert path.name not in FORBIDDEN_NAMES, path
        assert path.suffix != '.pyc', path


def test_example_root_resolves_in_checkout() -> None:
    root = get_example_root()
    assert root is not None
    assert (root / 'REQ' / 'REQ-001.md').is_file()


def test_example_root_missing_returns_none(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    class _Nothing:
        def is_dir(self) -> bool:
            return False

        def __truediv__(self, _other: str) -> '_Nothing':
            return self

    monkeypatch.setattr(init_cmd.importlib.resources, 'files', lambda _pkg: _Nothing())
    monkeypatch.setattr(init_cmd, '__file__', str(tmp_path / 'a' / 'b' / 'init_cmd.py'))
    assert get_example_root() is None


def test_init_example_writes_demo(tmp_path: Path) -> None:
    init_example(str(tmp_path))

    for rel in EXPECTED_FILES:
        assert (tmp_path / rel).is_file(), rel

    assert list((tmp_path / '.syntagmax' / 'tasks').glob('*.md'))
    _assert_clean_tree(tmp_path)


@pytest.mark.parametrize('kind', ['file', 'dir', 'git'])
def test_init_example_refuses_non_empty(tmp_path: Path, kind: str) -> None:
    if kind == 'file':
        (tmp_path / 'a.txt').write_text('x', encoding='utf-8')
    elif kind == 'dir':
        (tmp_path / 'sub').mkdir()
    else:
        (tmp_path / '.git').mkdir()

    before = sorted(p.name for p in tmp_path.iterdir())

    with pytest.raises(ExampleInitError, match='empty'):
        init_example(str(tmp_path))

    assert sorted(p.name for p in tmp_path.iterdir()) == before


def test_init_example_target_is_file(tmp_path: Path) -> None:
    target = tmp_path / 'f'
    target.write_text('x', encoding='utf-8')

    with pytest.raises(ExampleInitError, match='not a directory'):
        init_example(str(target))


def test_init_example_creates_missing_directory(tmp_path: Path) -> None:
    target = tmp_path / 'new' / 'demo'
    init_example(str(target))
    assert (target / 'REQ' / 'REQ-001.md').is_file()


def test_init_example_missing_resource(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(init_cmd, 'get_example_root', lambda: None)

    with pytest.raises(ExampleInitError, match='missing'):
        init_example(str(tmp_path))

    assert not any(tmp_path.iterdir())


def test_init_example_cleans_up_on_copy_failure(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    real_copy = init_cmd._copy_tree
    calls = {'n': 0}

    def flaky(source, target, created):
        calls['n'] += 1
        if calls['n'] == 3:
            raise OSError('disk full')
        real_copy(source, target, created)

    monkeypatch.setattr(init_cmd, '_copy_tree', flaky)
    target = tmp_path / 'demo'

    with pytest.raises(OSError):
        init_example(str(target))

    assert not target.exists()

    existing = tmp_path / 'existing'
    existing.mkdir()
    calls['n'] = 0

    with pytest.raises(OSError):
        init_example(str(existing))

    assert existing.is_dir()
    assert not any(existing.iterdir())


def test_init_example_files_are_writable(tmp_path: Path) -> None:
    init_example(str(tmp_path))
    assert all(os.access(p, os.W_OK) for p in tmp_path.rglob('*') if p.is_file())


def test_cli_init_example_and_help(tmp_path: Path) -> None:
    result = _invoke('--cwd', str(tmp_path), 'init', '--example')
    assert result.exit_code == 0, result.output
    assert (tmp_path / 'REQ' / 'REQ-001.md').is_file()

    again = _invoke('--cwd', str(tmp_path), 'init', '--example')
    assert again.exit_code != 0
    assert 'empty' in again.output

    help_result = _invoke('init', '--help')
    assert '--example' in help_result.output


def test_cli_init_without_example_unchanged(tmp_path: Path) -> None:
    result = _invoke('--cwd', str(tmp_path), 'init')
    assert result.exit_code == 0, result.output
    assert (tmp_path / '.syntagmax' / 'config.toml').is_file()
    assert (tmp_path / 'REQ' / 'REQ-001.md').is_file()
    assert not (tmp_path / 'SYS').exists()


def test_demo_commands_run(tmp_path: Path) -> None:
    init_example(str(tmp_path))

    analyze = _run([*CLI, '--render-tree', '--cwd', str(tmp_path), 'analyze'], tmp_path)
    assert analyze.returncode == 0, analyze.stdout + analyze.stderr

    trace = _run([*CLI, '--cwd', str(tmp_path), 'trace', '--child', 'REQ', '--parent', 'SYS'], tmp_path)
    assert trace.returncode == 0, trace.stdout + trace.stderr

    git = ['git', '-c', 'user.name=t', '-c', 'user.email=t@t']
    assert _run(['git', 'init', '-q'], tmp_path).returncode == 0
    assert _run(['git', 'add', '.'], tmp_path).returncode == 0
    assert _run([*git, 'commit', '-q', '-m', 'demo'], tmp_path).returncode == 0

    report = _run([*CLI, '--cwd', str(tmp_path), 'change', 'report', '--base', 'HEAD', '--target', 'working'], tmp_path)
    assert report.returncode == 0, report.stdout + report.stderr


@pytest.mark.slow
def test_packaging_and_clean_install(tmp_path: Path) -> None:
    """Build wheel + sdist, check contents, then run the demo from a wheel installed in a clean venv outside the repo."""
    if shutil.which('uv') is None:
        pytest.skip('uv not available')

    dist = tmp_path / 'dist'
    build = subprocess.run(['uv', 'build', '--out-dir', str(dist)], cwd=REPO_ROOT, capture_output=True, text=True, timeout=600)
    assert build.returncode == 0, build.stderr

    check = subprocess.run([sys.executable, str(REPO_ROOT / 'scripts' / 'check_example_archive.py'), str(dist)], capture_output=True, text=True)
    assert check.returncode == 0, check.stdout + check.stderr

    env_dir = tmp_path / 'venv'
    venv.create(env_dir, with_pip=True)
    bindir = env_dir / ('Scripts' if os.name == 'nt' else 'bin')
    py = bindir / ('python.exe' if os.name == 'nt' else 'python')
    wheel = next(dist.glob('*.whl'))

    install = subprocess.run([str(py), '-m', 'pip', 'install', '-q', str(wheel)], capture_output=True, text=True, timeout=900)
    assert install.returncode == 0, install.stderr

    work = tmp_path / 'work'
    work.mkdir()
    exe = [str(py), '-c', 'from syntagmax.cli import main; main()']

    assert _run([*exe, 'init', '--example'], work).returncode == 0
    assert (work / 'REQ' / 'REQ-001.md').is_file()
    analyze = _run([*exe, '--render-tree', 'analyze'], work)
    assert analyze.returncode == 0, analyze.stdout + analyze.stderr
    trace = _run([*exe, 'trace', '--child', 'REQ', '--parent', 'SYS'], work)
    assert trace.returncode == 0, trace.stdout + trace.stderr
