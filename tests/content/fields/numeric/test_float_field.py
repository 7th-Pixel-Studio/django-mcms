import pytest

from mcms.content.exceptions import FieldValidationError
from mcms.content.fields.numeric.float import FloatField


def test_metadata():
    field = FloatField(name="float")

    assert field.identifier == "float"
    assert field.python_type is float

    assert field.metadata.type_name == "Float"
    assert field.metadata.widget == "number"

    assert field.metadata.searchable is True
    assert field.metadata.sortable is True
    assert field.metadata.filterable is True


def test_valid_float():
    field = FloatField(name="float")

    field.validate(3.0)


def test_invalid_float():
    field = FloatField(name="float")

    with pytest.raises(FieldValidationError):
        field.validate("not a float")


def test_to_python():
    field = FloatField(name="float")

    assert field.to_python("3.14") == 3.14
