import pytest

from mcms.content.exceptions import FieldValidationError
from mcms.content.fields.boolean import BooleanField


def test_metadata():
    field = BooleanField(name="published")

    assert field.identifier == "boolean"
    assert field.python_type is bool

    assert field.metadata.type_name == "Boolean"
    assert field.metadata.widget == "checkbox"

    assert field.metadata.searchable is True
    assert field.metadata.sortable is True
    assert field.metadata.filterable is True


def test_to_python_from_bool():
    field = BooleanField(name="published")

    assert field.to_python(True) is True
    assert field.to_python(False) is False


def test_to_python_from_int():
    field = BooleanField(name="published")

    assert field.to_python(1) is True
    assert field.to_python(0) is False


def test_to_python_from_string():
    field = BooleanField(name="published")

    assert field.to_python("true") is True
    assert field.to_python("false") is False
    assert field.to_python("yes") is True
    assert field.to_python("no") is False
    assert field.to_python("on") is True
    assert field.to_python("off") is False


def test_to_python_returns_none():
    field = BooleanField(name="published")

    assert field.to_python(None) is None


def test_invalid_value_raises():
    field = BooleanField(name="published")

    with pytest.raises(FieldValidationError):
        field.to_python("maybe")
