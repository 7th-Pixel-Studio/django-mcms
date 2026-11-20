from datetime import time

import pytest

from mcms_content.exceptions import FieldValidationError
from mcms_content.fields.temporal.time import TimeField


def test_metadata():
    field = TimeField(name="opening_time")

    assert field.identifier == "time"
    assert field.python_type is time

    assert field.metadata.type_name == "Time"
    assert field.metadata.widget == "time"

    assert field.metadata.searchable is True
    assert field.metadata.sortable is True
    assert field.metadata.filterable is True


def test_to_python_accepts_time():
    field = TimeField(name="opening_time")

    value = time(9, 30)

    assert field.to_python(value) == value


def test_to_python_accepts_iso_string():
    field = TimeField(name="opening_time")

    value = field.to_python("09:30:15")

    assert value == time(9, 30, 15)


def test_to_python_returns_none():
    field = TimeField(name="opening_time")

    assert field.to_python(None) is None


def test_invalid_time_string():
    field = TimeField(name="opening_time")

    with pytest.raises(FieldValidationError):
        field.to_python("invalid")


def test_accepts_value_within_range():
    field = TimeField(
        name="opening_time",
        minimum=time(8, 0),
        maximum=time(17, 0),
    )

    field.validate(time(12, 0))


def test_rejects_before_minimum():
    field = TimeField(
        name="opening_time",
        minimum=time(8, 0),
    )

    with pytest.raises(FieldValidationError):
        field.validate(time(7, 59))


def test_rejects_after_maximum():
    field = TimeField(
        name="opening_time",
        maximum=time(17, 0),
    )

    with pytest.raises(FieldValidationError):
        field.validate(time(17, 1))
