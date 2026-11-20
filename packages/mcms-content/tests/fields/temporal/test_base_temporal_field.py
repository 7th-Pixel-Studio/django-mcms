from datetime import date

import pytest

from mcms_content.exceptions import FieldValidationError
from mcms_content.fields.base import FieldDefinition
from mcms_content.fields.temporal.base import BaseTemporalField


class DummyTemporalField(BaseTemporalField):
    """
    Concrete implementation for testing BaseTemporalField.
    """

    metadata = FieldDefinition(
        identifier="dummy_temporal",
        type_name="Dummy Temporal",
        python_type=date,
        widget="date",
    )

    def to_python(self, value):
        return value


def test_initialization_defaults():
    field = DummyTemporalField(
        name="published",
    )

    assert field.name == "published"
    assert field.label == "Published"
    assert field.required is False
    assert field.unique is False
    assert field.default is None
    assert field.help_text == ""

    assert field.minimum is None
    assert field.maximum is None


def test_initialization_custom_values():
    minimum = date(2024, 1, 1)
    maximum = date(2024, 12, 31)

    field = DummyTemporalField(
        name="published",
        label="Publish Date",
        required=True,
        unique=True,
        default=minimum,
        help_text="Publication date",
        minimum=minimum,
        maximum=maximum,
    )

    assert field.name == "published"
    assert field.label == "Publish Date"
    assert field.required is True
    assert field.unique is True
    assert field.default == minimum
    assert field.help_text == "Publication date"

    assert field.minimum == minimum
    assert field.maximum == maximum


def test_accepts_value_within_range():
    field = DummyTemporalField(
        name="published",
        minimum=date(2024, 1, 1),
        maximum=date(2024, 12, 31),
    )

    field.validate(date(2024, 6, 1))


def test_accepts_value_equal_to_minimum():
    minimum = date(2024, 1, 1)

    field = DummyTemporalField(
        name="published",
        minimum=minimum,
    )

    field.validate(minimum)


def test_accepts_value_equal_to_maximum():
    maximum = date(2024, 12, 31)

    field = DummyTemporalField(
        name="published",
        maximum=maximum,
    )

    field.validate(maximum)


def test_rejects_value_before_minimum():
    field = DummyTemporalField(
        name="published",
        minimum=date(2024, 1, 1),
    )

    with pytest.raises(FieldValidationError):
        field.validate(date(2023, 12, 31))


def test_rejects_value_after_maximum():
    field = DummyTemporalField(
        name="published",
        maximum=date(2024, 12, 31),
    )

    with pytest.raises(FieldValidationError):
        field.validate(date(2025, 1, 1))


def test_accepts_when_no_minimum_or_maximum():
    field = DummyTemporalField(
        name="published",
    )

    field.validate(date(1900, 1, 1))
    field.validate(date(9999, 12, 31))


def test_identifier_property():
    field = DummyTemporalField(name="published")

    assert field.identifier == "dummy_temporal"


def test_python_type_property():
    field = DummyTemporalField(name="published")

    assert field.python_type is date


def test_required_validation_is_inherited():
    field = DummyTemporalField(
        name="published",
        required=True,
    )

    with pytest.raises(FieldValidationError):
        field.validate(None)
