import pytest

from mcms.content.exceptions import FieldValidationError
from mcms.content.fields.objects.dict import DictField


def test_dict_field_accepts_dict():
    field = DictField(name="data")

    field.validate(
        {
            "name": "Michael",
            "age": 30,
        }
    )


def test_dict_field_rejects_non_dict():
    field = DictField(name="data")

    with pytest.raises(FieldValidationError):
        field.validate("not a dictionary")


def test_optional_dict_field_accepts_none():
    field = DictField(
        name="data",
        required=False,
    )

    field.validate(None)
