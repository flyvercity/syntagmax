# SPDX-License-Identifier: MIT
# Description: Tests for the `date` metamodel attribute type.

import datetime
import tomllib
from pathlib import Path

import pytest

from syntagmax.analyse import ArtifactValidator
from syntagmax.artifact import Artifact, FileLocation
from syntagmax.errors import FatalError
from syntagmax.i18n import setup_i18n
from syntagmax.metamodel import load_metamodel
from syntagmax.report import CAT_ATTRIBUTE

MODEL = """
artifact REQ:
    id is string
    attribute due is {presence} {multiple}date
    attribute contents is mandatory string
"""

CONDITIONAL_MODEL = """
artifact REQ:
    id is string
    attribute active is mandatory boolean
    attribute due is mandatory date if active
    attribute contents is mandatory string
"""

VALID = [
    '2026-11-28',
    '2026-11-28T12:30:00',
    '2026-11-28 12:30',
    '2026-11-28T12:30:00+03:00',
    '2026-11-28T12:30:00Z',
    datetime.date(2026, 11, 28),
    datetime.datetime(2026, 11, 28, 12, 30),
]

INVALID = [
    '28/11/2026',
    'May',
    '12:30',
    '',
    '2026',
    '20261128',
    '2026-11',
    '2026-W48',
    '2026-332',
    '2026-13-45',
    ' 2026-11-28',
    '2026-11-28 ',
    '2026-11-28T25:00:00',
    '2026-11-28_12:30',
    '2026-11-28+03:00',
    '2026-11-28\n',
    5,
    0,
    1.5,
    True,
    False,
    None,
]


@pytest.fixture(autouse=True)
def reset_i18n():
    yield
    setup_i18n('en')


def _load(tmp_path, text):
    model_file = tmp_path / 'model.syntagmax'
    model_file.write_text(text, encoding='utf-8')
    errors = []
    return load_metamodel(model_file, errors)


def _validate(metamodel, fields):
    art = Artifact(None)
    art.atype = 'REQ'
    art.aid = 'R1'
    art.fields = {'id': 'R1', 'contents': 'hello', **fields}
    art.location = FileLocation('f1.md')
    return ArtifactValidator(metamodel, {'R1': art}).validate(art)


@pytest.fixture
def mandatory_model(tmp_path):
    return _load(tmp_path, MODEL.format(presence='mandatory', multiple=''))


class TestParsing:
    def test_mandatory_date(self, mandatory_model):
        rules = mandatory_model['artifacts']['REQ']['attributes']['due']
        assert len(rules) == 1
        assert rules[0]['type_info'] == {'type': 'date'}
        assert rules[0]['presence'] == 'mandatory'

    def test_optional_multiple_date(self, tmp_path):
        mm = _load(tmp_path, MODEL.format(presence='optional', multiple='multiple '))
        rule = mm['artifacts']['REQ']['attributes']['due'][0]
        assert rule['type_info'] == {'type': 'date'}
        assert rule['multiple'] is True
        assert rule['presence'] == 'optional'

    def test_conditional_date(self, tmp_path):
        mm = _load(tmp_path, CONDITIONAL_MODEL)
        rule = mm['artifacts']['REQ']['attributes']['due'][0]
        assert rule['type_info'] == {'type': 'date'}
        assert rule['condition']['anchor'] == 'active'

    def test_unknown_type_still_errors(self, tmp_path):
        with pytest.raises(FatalError):
            _load(tmp_path, MODEL.format(presence='mandatory', multiple='').replace('date', 'datetime'))


class TestValidation:
    @pytest.mark.parametrize('value', VALID, ids=repr)
    def test_valid(self, mandatory_model, value):
        assert not _validate(mandatory_model, {'due': value})

    @pytest.mark.parametrize('value', INVALID, ids=repr)
    def test_invalid(self, mandatory_model, value):
        errors = _validate(mandatory_model, {'due': value})
        assert len(errors) == 1
        assert errors[0].category == CAT_ATTRIBUTE
        assert "Attribute 'due' value" in str(errors[0])
        assert 'is not a valid date' in str(errors[0])

    def test_multiple_valid_list(self, tmp_path):
        mm = _load(tmp_path, MODEL.format(presence='optional', multiple='multiple '))
        assert not _validate(mm, {'due': ['2026-11-28', '2026-12-01T10:00:00']})

    def test_multiple_invalid_item(self, tmp_path):
        mm = _load(tmp_path, MODEL.format(presence='optional', multiple='multiple '))
        errors = _validate(mm, {'due': ['2026-11-28', 'May']})
        assert len(errors) == 1
        assert "value 'May' is not a valid date" in str(errors[0])

    def test_multiple_scalar_given(self, tmp_path):
        mm = _load(tmp_path, MODEL.format(presence='optional', multiple='multiple '))
        errors = _validate(mm, {'due': '2026-11-28'})
        assert errors
        assert any('multiple' in str(e) for e in errors)

    def test_conditional_mandatory_when_anchor_true(self, tmp_path):
        mm = _load(tmp_path, CONDITIONAL_MODEL)
        assert _validate(mm, {'active': 'true'})  # missing due
        assert not _validate(mm, {'active': 'true', 'due': '2026-11-28'})
        assert _validate(mm, {'active': 'true', 'due': 'May'})

    def test_conditional_absent_when_anchor_false(self, tmp_path):
        mm = _load(tmp_path, CONDITIONAL_MODEL)
        assert not _validate(mm, {'active': 'false'})


class TestLocalization:
    def test_english_message(self, mandatory_model):
        errors = _validate(mandatory_model, {'due': 'May'})
        assert "Attribute 'due' value 'May' is not a valid date" in str(errors[0])

    def test_russian_message(self, mandatory_model):
        setup_i18n('ru')
        errors = _validate(mandatory_model, {'due': 'May'})
        assert "Значение 'May' атрибута 'due' не является допустимой датой" in str(errors[0])


class TestPackaging:
    def test_dependency_declared_and_frozen(self):
        data = tomllib.loads((Path(__file__).parent.parent / 'pyproject.toml').read_text(encoding='utf-8'))
        deps = data['project']['dependencies']
        dep = next(d for d in deps if d.startswith('python-dateutil'))
        assert '<' in dep and '>=' in dep
        assert 'dateutil' in data['tool']['cxfreeze']['build_exe']['packages']
