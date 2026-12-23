# SPDX-License-Identifier: MIT

# Author: Boris Resnick
# Created: 2025-03-29
# Description: Syntagmax Requirement Management System (RMS) CLI Tool.

import logging as lg
import sys
import os
import traceback
from pathlib import Path
from typing import Any
from importlib.metadata import version

import click
from rich.console import Console
from rich.logging import RichHandler

import syntagmax.utils as u
import syntagmax.json_output as jo
from syntagmax.config import Params
from syntagmax.errors import RMSException, FatalError
from syntagmax.main import process, public_steps
from syntagmax.init_cmd import init_project, init_example, ExampleInitError
from syntagmax.cli_publish import publish
from syntagmax.cli_change import change
from syntagmax.cli_edit import edit
from syntagmax.cli_tools import trace, mcp, schema, ci
from syntagmax.cli_ai import ai


@click.group(help='RMS Entry Point')
@click.version_option(version('syntagmax'))
@click.pass_context
@click.option('--log', 'log_level', type=click.Choice(['debug', 'info', 'warning', 'error', 'silent'], case_sensitive=False),
              default=None, help='Console log verbosity level')
@click.option('--warnings-as-errors/--no-warnings-as-errors', 'warnings_as_errors', default=None,
              help='Treat all warnings as fatal errors')
@click.option('--render-tree', is_flag=True, help='Render the artifact tree')
@click.option('--cwd', type=click.Path(exists=True), help='Change the working directory')
@click.option('--no-git', is_flag=True, help='Skip git history extraction')
@click.option('--json', 'json_output', is_flag=True, help='Emit machine-readable JSON reports instead of Markdown/CSV')
@click.option('--lang', 'language', type=click.Choice(['en', 'ru']), default=None, help='Output language (en, ru)')
@click.option('-f', '--config-file', type=click.Path(), default='.syntagmax/config.toml', help='Path to config file')
def rms(ctx: click.Context, **kwargs: dict[str, Any]):
    from syntagmax.log_utils import LOG_LEVEL_MAP, WarningsAsErrorsHandler, set_warnings_handler

    log_level = kwargs.get('log_level')
    warnings_as_errors = kwargs.get('warnings_as_errors')

    # Initial setup - before config resolution
    initial_display = LOG_LEVEL_MAP.get(log_level, lg.INFO) if log_level else lg.INFO
    json_output = bool(kwargs.get('json_output'))

    # In JSON mode stdout is reserved for the JSON document: pprint and logging go to stderr.
    # The console is (re)set on every invocation so state never leaks between in-process runs.
    u.use_stderr(json_output)
    handler = RichHandler(console=Console(stderr=True)) if json_output else RichHandler()
    handler.setLevel(initial_display)

    # Root level depends on wae
    if warnings_as_errors:
        root_level = min(initial_display, lg.WARNING)
    else:
        root_level = initial_display

    lg.basicConfig(level=root_level, handlers=[handler], force=True)

    if warnings_as_errors:
        wae_handler = WarningsAsErrorsHandler()
        lg.getLogger().addHandler(wae_handler)
        set_warnings_handler(wae_handler)

    ctx.obj = Params(**kwargs)  # type: ignore

    if ctx.obj['cwd']:
        lg.info(f'Changing working directory to: {ctx.obj["cwd"]}')
        os.chdir(ctx.obj['cwd'])


@rms.result_callback()
@click.pass_context
def process_result(ctx, result, **kwargs):
    from syntagmax.log_utils import get_warnings_handler, _cleanup_logging

    handler = get_warnings_handler()
    warnings = list(handler.warnings) if handler else []
    _cleanup_logging()

    # Check both CLI flag and handler presence (config may have enabled WAE)
    if (kwargs.get('warnings_as_errors') or handler) and warnings:
        raise FatalError(warnings)

    # `analyze` returns its error count; a positive count makes the process fail (CI gating).
    if isinstance(result, int) and not isinstance(result, bool) and result > 0:
        ctx.exit(1)


@rms.command(help='Initialize a new Syntagmax project')
@click.option('--example', is_flag=True, help='Write the obsidian-driver demo project (the target directory must be empty)')
@click.pass_context
def init(ctx: click.Context, example: bool):
    cwd = ctx.obj.get('cwd') if ctx.obj else None

    if example:
        try:
            target = init_example(cwd)
        except ExampleInitError as e:
            raise click.ClickException(str(e))

        u.pprint(f'[green]Wrote the example project to {target}.[/green]')
        u.pprint('Next steps:')
        u.pprint('  syntagmax --render-tree analyze')
        u.pprint('  syntagmax trace --child REQ --parent SYS')
        u.pprint('  git init; git add .; git commit -m demo  # then:')
        u.pprint('  syntagmax change report --base HEAD --target working')
        return

    init_project(cwd)
    u.pprint('[green]Initialized a new Syntagmax project.[/green]')


@rms.command(help='Run full analysis of the project')
@click.pass_obj
@click.option('--allow-dirty-worktree', is_flag=True, help='Allow analysis on a dirty git worktree')
@click.option('--suppress-tracing', is_flag=True, help='Suppress tracing model errors')
@click.option('--tasks', is_flag=True, help='Enable task generation (overrides config)')
@click.option('--output', default=None, help='Report output file or "console" for stdout (default: <output_path>/report.md, or report.json with --json)')
@click.argument('step', type=click.Choice(public_steps()), default='metrics')
def analyze(obj: Params, allow_dirty_worktree: bool, suppress_tracing: bool, tasks: bool, output: str | None, step: str):

    obj['allow_dirty_worktree'] = allow_dirty_worktree
    obj['suppress_tracing'] = suppress_tracing
    obj['tasks'] = tasks
    config = u.load_config_or_exit(obj, obj['config_file'])
    report = process(step, config)

    json_mode = jo.is_json(obj)

    if output is None:
        output = str(config.output_dir() / ('report.json' if json_mode else 'report.md'))

    if json_mode:
        jo.emit(jo.envelope('analyze', **report.to_dict()), output)
    else:
        markdown = report.render()

        if output == 'console':
            print(markdown)
        else:
            output_path = Path(output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(markdown, encoding='utf-8')

    error_count = len(report.errors)
    if output != 'console':
        summary = f'Report written to {output}'
        if error_count:
            summary += f', {error_count} error(s) found'
        color = 'yellow' if error_count else 'green'
        u.pprint(f'[{color}]{summary}[/{color}]')

    return error_count


rms.add_command(publish)
rms.add_command(change)
rms.add_command(trace)
rms.add_command(edit)
rms.add_command(mcp)
rms.add_command(schema)
rms.add_command(ci)
rms.add_command(ai)


def main():
    try:
        rms()

    except FatalError as e:
        u.pprint(f'[red]{len(e.errors)} fatal error(s): {e.errors[0]}[/red]')
        sys.exit(1)

    except RMSException as e:
        u.pprint(f'[red]Failed: {e}[/red]')
        sys.exit(2)

    except Exception as e:
        u.pprint(f'[red]Failed: {e}[/red]')
        traceback.print_exc()
        sys.exit(3)


if __name__ == '__main__':
    main()
