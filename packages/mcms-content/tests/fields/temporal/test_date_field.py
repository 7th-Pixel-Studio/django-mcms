from datetime import date

import pytest

from mcms_content.exceptions import FieldValidationError
from mcms_content.fields.temporal.date import DateField


def test_metadata():
    field = DateField(name="published")

    assert field.identifier == "date"
    assert field.python_type is date

    assert field.metadata.type_name == "Date"
    assert field.metadata.widget == "date"

    assert field.metadata.searchable is True
    assert field.metadata.sortable is True
    assert field.metadata.filterable is True


def test_to_python_accepts_date():
    field = DateField(name="published")

    value = date.today()

    assert field.to_python(value) == value


def test_to_python_accepts_iso_string():
    field = DateField(name="published")

    assert field.to_python("2026-07-14") == date(
        2026,
        7,
        14,
    )


def test_invalid_date_string():
    field = DateField(name="published")

    with pytest.raises(FieldValidationError):
        field.to_python("not-a-date")


def test_rejects_before_minimum():
    field = DateField(
        name="published",
        minimum=date(2020, 1, 1),
    )

    with pytest.raises(FieldValidationError):
        field.validate(date(2019, 12, 31))


def test_rejects_after_maximum():
    field = DateField(
        name="published",
        maximum=date(2020, 12, 31),
    )

    with pytest.raises(FieldValidationError):
        field.validate(date(2021, 1, 1))


def test_accepts_value_within_range():
    field = DateField(
        name="published",
        minimum=date(2020, 1, 1),
        maximum=date(2020, 12, 31),
    )

    field.validate(date(2020, 6, 15))


def test_validate_accepts_no_limits():
    field = DateField(name="date")

    field.minimum = None
    field.maximum = None

    field.validate(date(2020, 4, 5))


def test_validate_accepts_only_minimum():
    field = DateField(name="date")

    field.minimum = date(2025, 1, 1)
    field.maximum = None

    field.validate(date(2026, 1, 1))


def test_validate_accepts_only_maximum():
    field = DateField(name="date")

    field.minimum = None
    field.maximum = date(2025, 12, 31)

    field.validate(date(2024, 1, 1))


def test_validate_accepts_equal_limits():
    value = date(2025, 5, 20)

    field = DateField(name="date")

    field.minimum = value
    field.maximum = value

    field.validate(value)


def test_validate_accepts_valid_range():
    field = DateField(name="date")

    field.minimum = date(2025, 1, 1)
    field.maximum = date(2025, 12, 31)

    field.validate(date(2025, 6, 1))


def test_validate_rejects_minimum_greater_than_maximum():
    field = DateField(name="date")

    field.minimum = date(2025, 12, 31)
    field.maximum = date(2025, 1, 1)

    with pytest.raises(FieldValidationError):
        field.validate(date(2025, 1, 1))
