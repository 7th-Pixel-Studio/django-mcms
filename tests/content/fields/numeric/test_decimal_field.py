from decimal import Decimal

import pytest

from mcms.content.exceptions import FieldValidationError
from mcms.content.fields.numeric.decimal import DecimalField


def test_metadata():
    field = DecimalField(name="decimal")

    assert field.identifier == "decimal"
    assert field.python_type is Decimal

    assert field.metadata.type_name == "Decimal"
    assert field.metadata.widget == "number"

    assert field.metadata.searchable is True
    assert field.metadata.sortable is True
    assert field.metadata.filterable is True


def test_decimal_field_configuration():
    field = DecimalField(
        name="price",
        max_digits=8,
        decimal_places=3,
    )

    assert field.max_digits == 8
    assert field.decimal_places == 3


def test_valid_decimal():
    field = DecimalField(name="decimal")

    field.validate(Decimal("3.0"))


def test_invalid_decimal():
    field = DecimalField(name="decimal")

    with pytest.raises(FieldValidationError):
        field.validate("not a decimal")


def test_to_python():
    field = DecimalField(name="decimal")

    assert field.to_python("3.14") == Decimal("3.14")


def test_to_python_returns_decimal():
    field = DecimalField(name="price")

    value = field.to_python("12.34")

    assert value == Decimal("12.34")
    assert isinstance(value, Decimal)


def test_trailing_zeros_count_as_decimal_places():
    field = DecimalField(
        name="price",
        max_digits=6,
        decimal_places=2,
    )

    with pytest.raises(FieldValidationError):
        field.validate(Decimal("1.230"))


def test_rejects_too_many_whole_digits():
    field = DecimalField(
        name="price",
        max_digits=5,
        decimal_places=2,
    )

    with pytest.raises(FieldValidationError):
        field.validate(Decimal("1234.5"))


def test_accepts_value_within_limits():
    field = DecimalField(
        name="price",
        max_digits=5,
        decimal_places=2,
    )

    field.validate(Decimal("999.99"))


def test_rejects_excess_decimal_places():
    field = DecimalField(
        name="price",
        max_digits=5,
        decimal_places=2,
    )

    with pytest.raises(FieldValidationError):
        field.validate(Decimal("12.345"))


def test_rejects_excess_total_digits():
    field = DecimalField(
        name="price",
        max_digits=5,
        decimal_places=2,
    )

    with pytest.raises(FieldValidationError):
        field.validate(Decimal("1234.56"))
