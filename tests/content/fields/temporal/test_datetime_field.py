from datetime import datetime

import pytest

from mcms.content.exceptions import FieldValidationError
from mcms.content.fields.temporal.datetime import DateTimeField


def test_metadata():
    field = DateTimeField(name="published_at")

    assert field.identifier == "datetime"
    assert field.python_type is datetime

    assert field.metadata.type_name == "DateTime"
    assert field.metadata.widget == "datetime-local"

    assert field.metadata.searchable is True
    assert field.metadata.sortable is True
    assert field.metadata.filterable is True


def test_to_python_accepts_datetime():
    field = DateTimeField(name="published_at")

    value = datetime(2026, 7, 14, 12, 30)

    assert field.to_python(value) == value


def test_to_python_accepts_iso_string():
    field = DateTimeField(name="published_at")

    value = field.to_python("2026-07-14T12:30:45")

    assert value == datetime(
        2026,
        7,
        14,
        12,
        30,
        45,
    )


def test_invalid_datetime_string():
    field = DateTimeField(name="published_at")

    with pytest.raises(FieldValidationError):
        field.to_python("not-a-datetime")


def test_rejects_before_minimum():
    field = DateTimeField(
        name="published_at",
        minimum=datetime(2026, 1, 1),
    )

    with pytest.raises(FieldValidationError):
        field.validate(datetime(2025, 12, 31, 23, 59))


def test_rejects_after_maximum():
    field = DateTimeField(
        name="published_at",
        maximum=datetime(2026, 12, 31),
    )

    with pytest.raises(FieldValidationError):
        field.validate(datetime(2027, 1, 1))


def test_accepts_value_within_range():
    field = DateTimeField(
        name="published_at",
        minimum=datetime(2026, 1, 1),
        maximum=datetime(2026, 12, 31, 23, 59, 59),
    )

    field.validate(datetime(2026, 6, 1, 10, 30))
