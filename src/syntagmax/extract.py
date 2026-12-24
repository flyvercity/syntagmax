# SPDX-License-Identifier: MIT

# Author: Boris Resnick
# Created: 2025-04-06
# Description: Extracts artifacts from a given file using the appropriate extractor

import logging as lg

from syntagmax.extractors.text import TextExtractor
from syntagmax.extractors.sidecar import SidecarExtractor
from syntagmax.extractors.obsidian import ObsidianExtractor
from syntagmax.extractors.ipynb import IPynbExtractor
from syntagmax.extractors.simple_markdown import SimpleMarkdownExtractor
from syntagmax.artifact import Artifact, UNDEFINED_ID
from syntagmax.config import Config
from syntagmax.i18n import _
from syntagmax.report import ReportError, CAT_EXTRACTION, CAT_DUPLICATE
from syntagmax.utils import pprint


EXTRACTORS = {
    'text': TextExtractor,
    'sidecar': SidecarExtractor,
    'obsidian': ObsidianExtractor,
    'ipynb': IPynbExtractor,
    'simple-markdown': SimpleMarkdownExtractor,
}


def get_extractor_class(driver: str, record_name: str | None = None):
    if driver not in EXTRACTORS:
        from syntagmax.errors import ConfigurationError

        ctx = f' in input record "{record_name}"' if record_name else ''
        supported = ', '.join(sorted(EXTRACTORS))
        raise ConfigurationError(f'Unknown driver "{driver}"{ctx}. Supported drivers: {supported}')
    return EXTRACTORS[driver]


def print_artifact(artifact: Artifact):
    pprint(f'[magenta]{artifact.driver}[/magenta] :: [cyan]{artifact.atype}[/cyan] :: [green]{artifact.aid}[/green] (parents: {len(artifact.pids)})')


def extract(config: Config, errors) -> list[Artifact]:
    artifacts: list[Artifact] = []

    for record in config.input_records():
        lg.debug(f'Processing record: {record.name} ({record.driver})')
        extractor = get_extractor_class(record.driver, record.name)(config, record, config.metamodel)
        record_artifacts, record_errors = extractor.extract()
        artifacts.extend(record_artifacts)
        errors.extend(ReportError(message=err, category=CAT_EXTRACTION, input_record=record.name) for err in record_errors)

    if config.params.get('log_level') == 'debug':
        lg.debug('Listing raw artifacts:')

        for artifact in artifacts:
            print_artifact(artifact)

    return artifacts


def build_artifact_map(artifacts_list: list[Artifact], errors) -> dict[str, Artifact]:
    artifacts: dict[str, Artifact] = {}

    for a in artifacts_list:
        if not a.aid or a.aid == UNDEFINED_ID:
            errors.append(
                ReportError(
                    message=_('Artifact {atype} at {location} has no ID').format(atype=a.atype, location=a.location),
                    category=CAT_EXTRACTION,
                    input_record=a.record.name if a.record else None,
                    artifact_type=a.atype,
                    file_path=a.location.filepath() if a.location else None,
                )
            )
            continue
        if a.aid in artifacts:
            errors.append(
                ReportError(
                    message=_('Duplicate artifact ID: {aid} at {location} (already defined at {other_location})').format(
                        aid=a.aid, location=a.location, other_location=artifacts[a.aid].location
                    ),
                    category=CAT_DUPLICATE,
                    input_record=a.record.name if a.record else None,
                    artifact_id=a.aid,
                    artifact_type=a.atype,
                    file_path=a.location.filepath() if a.location else None,
                )
            )
            continue
        artifacts[a.aid] = a

    return artifacts
