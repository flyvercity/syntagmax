# SPDX-License-Identifier: MIT

# Author: Boris Resnick
# Description: Syntagmax CLI - Publish command.

import copy
import logging as lg
from pathlib import Path

import click

import syntagmax.json_output as jo
import syntagmax.utils as u
from syntagmax.config import Params
from syntagmax.errors import ConfigurationError, ExternalToolError


def _run_pandoc_conversion(md_path: Path, docx: bool, pdf: bool, reference_doc: Path | None = None) -> bool:
    """Run Pandoc conversion for the given Markdown file."""
    from syntagmax.pandoc import convert

    formats = []
    if docx:
        formats.append(('docx', md_path.with_suffix('.docx')))
    if pdf:
        formats.append(('pdf', md_path.with_suffix('.pdf')))

    success_all = True
    for fmt, out_path in formats:
        success, message = convert(md_path, out_path, fmt, reference_doc=reference_doc if fmt == 'docx' else None, resource_path=md_path.parent)
        if success:
            u.pprint(f'[green]Converted to {fmt.upper()}: {out_path}[/green]')
        else:
            u.pprint(f'[red]Pandoc conversion to {fmt.upper()} failed: {message}[/red]')
            success_all = False
    return success_all


def _copy_manifest_images(manifest, output_dir: Path):
    """Copy images from the manifest to output_dir/images/, with stale cleanup."""
    import shutil

    if not manifest:
        return

    images_dir = output_dir / 'images'

    # Clean stale images
    if images_dir.exists():
        for f in images_dir.iterdir():
            if f.is_file():
                f.unlink()
    else:
        images_dir.mkdir(parents=True, exist_ok=True)

    copied = 0
    for source, target_rel in manifest.entries.items():
        dest = output_dir / target_rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        if source.exists():
            shutil.copy2(source, dest)
            copied += 1
        else:
            lg.warning(f'Image source file not found, skipping: {source}')

    if copied:
        u.pprint(f'[green]Copied {copied} image(s) to {images_dir}[/green]')


def _count_tree_blocks(tree) -> tuple[int, int, int]:
    """Return (num_artifacts, num_text_blocks, num_error_blocks) in `tree`."""
    from syntagmax.blocks import ArtifactBlock, ErrorBlock, TextBlock

    num_artifacts = 0
    num_text_blocks = 0
    num_error_blocks = 0
    for inp in tree.inputs:
        for f in inp.files:
            for b in f.blocks:
                if isinstance(b, ArtifactBlock):
                    num_artifacts += 1
                elif isinstance(b, TextBlock):
                    num_text_blocks += 1
                elif isinstance(b, ErrorBlock):
                    num_error_blocks += 1
    return num_artifacts, num_text_blocks, num_error_blocks


@click.command(help='Publish project to markdown document(s)')
@click.pass_obj
@click.argument('records', nargs=-1)
@click.option('--all', 'publish_all', is_flag=True, help='Publish all input records')
@click.option('--single', is_flag=True, help='Compile all published records sequentially into a single file')
@click.option('--output', 'output_path', type=click.Path(), default=None, help='Output directory or file path')
@click.option('-f', '--config-file', type=click.Path(), default=None, help='Path to config file')
@click.option('--date-suffix', is_flag=True, help='Append date suffix to filenames (only valid when publishing separate files)')
@click.option('--docx', is_flag=True, help='Convert output to DOCX via Pandoc')
@click.option('--pdf', is_flag=True, help='Convert output to PDF via Pandoc')
@click.option('--docx-template', 'docx_template_path', default=None, help='Override DOCX reference template path (use "none" to disable)')
@click.option('--pre-filter', 'pre_filter_name', default=None, help='Run a pre-publishing block filter plugin')
def publish(
    obj: Params,
    records: tuple[str, ...],
    publish_all: bool,
    single: bool,
    output_path: str | None,
    config_file: str | None,
    date_suffix: bool,
    docx: bool,
    pdf: bool,
    docx_template_path: str | None,
    pre_filter_name: str | None,
):
    from datetime import datetime
    from syntagmax.plugin import find_plugin_by_name, run_block_transforms, run_markdown_transforms, run_pre_filter
    from syntagmax.publish import build_block_tree, render_block_tree

    if jo.is_json(obj):
        raise click.UsageError('--json is not supported for publish: the published document is Markdown, not a report.')

    if not records and not publish_all:
        raise click.UsageError('Either RECORD names or --all must be specified.')

    if single and date_suffix:
        raise click.UsageError('--date-suffix cannot be combined with --single.')

    effective_config = config_file or obj['config_file']
    config = u.load_config_or_exit(obj, effective_config)

    available_records = {r.name: r for r in config.input_records()}
    selected_records = []

    if publish_all:
        selected_records = list(config.input_records())
    else:
        for r_name in records:
            if r_name not in available_records:
                raise ConfigurationError(f'Input record "{r_name}" not found in config.')
            selected_records.append(available_records[r_name])

    if not single:
        for record in selected_records:
            safe_record_name = Path(record.name).name.replace('/', '_').replace('\\', '_')
            if safe_record_name in ('.', '..') or not safe_record_name:
                raise ConfigurationError(f'Invalid record name for output filename: "{record.name}".')

    if output_path is None:
        if single:
            output_path = str(config.output_dir() / 'publish' / 'published.md')
        else:
            output_path = str(config.output_dir() / 'publish') + '/'

    # Resolve DOCX template helper
    def _resolve_template_for_record(record):
        """Resolve the DOCX template for a given record."""
        if docx_template_path is not None:
            if docx_template_path.lower() == 'none':
                return None
            cli_template = Path(docx_template_path)
            if not cli_template.exists():
                raise ConfigurationError([f'DOCX template not found: {cli_template} (--docx-template)'])
            return cli_template
        from syntagmax.pandoc import resolve_docx_template

        pub_config = config.load_publish_config(record)
        return resolve_docx_template(pub_config, record.name, config.root_dir())

    # Validate DOCX templates upfront so missing template fails fast as ConfigurationError (78)
    resolved_templates: dict[str, Path | None] = {}
    if docx and selected_records:
        for record in selected_records:
            resolved_templates[record.name] = _resolve_template_for_record(record)

    # Check Pandoc availability once if conversion is requested (Markdown is still written first)
    pandoc_available = False
    if docx or pdf:
        from syntagmax.pandoc import check_pandoc

        pandoc_available = check_pandoc()

    base_tree, block_errors = build_block_tree(config)
    for err in block_errors:
        u.pprint(f'[red]Error: {err}[/red]')

    validation_error_count = len(block_errors)
    out_p = Path(output_path)

    if single:
        tree = base_tree
        selected_names = {r.name for r in selected_records}
        tree.inputs = [inp for inp in tree.inputs if inp.name in selected_names]

        # Run plugin block transforms
        tree = run_block_transforms(config.plugins(), tree, config)

        # Run pre-publishing block filter if specified
        if pre_filter_name:
            pre_filter_plugin = find_plugin_by_name(config.plugins(), pre_filter_name)
            tree = run_pre_filter(pre_filter_plugin, tree, config)

        markdown, manifest = render_block_tree(tree, config, multi_record=(len(selected_records) > 1))

        # Run plugin markdown transforms
        markdown = run_markdown_transforms(config.plugins(), markdown, config)

        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(markdown, encoding='utf-8')

        # Copy images
        _copy_manifest_images(manifest, out_p.parent)

        num_artifacts, num_text_blocks, num_error_blocks = _count_tree_blocks(tree)
        validation_error_count += num_error_blocks

        u.pprint(f'[green]Published consolidated report to {out_p} ({num_artifacts} artifacts, {num_text_blocks} text blocks)[/green]')

        if docx or pdf:
            if not pandoc_available:
                raise ExternalToolError('pandoc executable not found in PATH (required for --docx / --pdf conversion).')
            reference_doc = None
            if docx and selected_records:
                reference_doc = resolved_templates[selected_records[0].name]
                if len(selected_records) > 1 and docx_template_path is None:
                    for rec in selected_records[1:]:
                        other_template = resolved_templates[rec.name]
                        if other_template != reference_doc:
                            tpl_name = str(reference_doc) if reference_doc else 'none'
                            u.pprint(f'[yellow]Warning: Conflicting DOCX templates across records in --single mode. Using: {tpl_name}[/yellow]')
                            break
            if not _run_pandoc_conversion(out_p, docx, pdf, reference_doc=reference_doc):
                raise ExternalToolError('Pandoc conversion failed.')
    else:
        out_p.mkdir(parents=True, exist_ok=True)
        date_str = datetime.now().strftime('%Y-%m-%d')

        from syntagmax.publish_context import ImageManifest

        combined_manifest = ImageManifest()
        published_files: list[tuple[Path, object]] = []  # (file_path, record) for deferred Pandoc

        for record in selected_records:
            tree = copy.deepcopy(base_tree)
            tree.inputs = [inp for inp in tree.inputs if inp.name == record.name]

            # Run plugin block transforms
            tree = run_block_transforms(config.plugins(), tree, config)

            # Run pre-publishing block filter if specified
            if pre_filter_name:
                pre_filter_plugin = find_plugin_by_name(config.plugins(), pre_filter_name)
                tree = run_pre_filter(pre_filter_plugin, tree, config)

            markdown, manifest = render_block_tree(tree, config, multi_record=False)

            # Run plugin markdown transforms
            markdown = run_markdown_transforms(config.plugins(), markdown, config)

            combined_manifest.merge(manifest)

            safe_record_name = Path(record.name).name.replace('/', '_').replace('\\', '_')
            filename = f'{safe_record_name}_{date_str}.md' if date_suffix else f'{safe_record_name}.md'

            file_path = out_p / filename
            file_path.write_text(markdown, encoding='utf-8')

            num_artifacts, num_text_blocks, num_error_blocks = _count_tree_blocks(tree)
            validation_error_count += num_error_blocks

            u.pprint(f'[green]Published {record.name} to {file_path} ({num_artifacts} artifacts, {num_text_blocks} text blocks)[/green]')

            published_files.append((file_path, record))

        # Copy images before Pandoc conversion so images/ is available on disc
        _copy_manifest_images(combined_manifest, out_p)

        # Pandoc conversion (images now present)
        if docx or pdf:
            if not pandoc_available:
                raise ExternalToolError('pandoc executable not found in PATH (required for --docx / --pdf conversion).')
            conversion_failed = False
            for file_path, record in published_files:
                reference_doc = resolved_templates[record.name] if docx else None
                if not _run_pandoc_conversion(file_path, docx, pdf, reference_doc=reference_doc):
                    conversion_failed = True
            if conversion_failed:
                raise ExternalToolError('Pandoc conversion failed for one or more outputs.')

    return validation_error_count
