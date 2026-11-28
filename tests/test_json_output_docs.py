# SPDX-License-Identifier: MIT
# Description: The JSON examples in docs/reference/json-output.md must validate against the shipped schemas.

import json
import re
from pathlib import Path

import pytest

from json_helpers import validate

DOC = Path(__file__).parent.parent / 'docs' / 'reference' / 'json-output.md'
EXAMPLE_RE = re.compile(r'```json (analyze|change|trace)\n(.*?)\n```', re.DOTALL)


def test_each_report_has_an_example():
    names = {m.group(1) for m in EXAMPLE_RE.finditer(DOC.read_text(encoding='utf-8'))}
    assert names == {'analyze', 'change', 'trace'}


@pytest.mark.parametrize('name', ['analyze', 'change', 'trace'])
def test_example_validates_against_schema(name: str):
    text = DOC.read_text(encoding='utf-8')
    block = next(m.group(2) for m in EXAMPLE_RE.finditer(text) if m.group(1) == name)
    validate(json.loads(block), name)
