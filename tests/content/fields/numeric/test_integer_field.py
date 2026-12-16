import pytest

from mcms.content.exceptions import FieldValidationError
from mcms.content.fields.numeric.integer import IntegerField

# ============================================================================
# Initialisation
# ============================================================================


def test_defaults():
    field = IntegerField(name="number")

    assert field.name == "number"
    assert field.label == "Number"

    assert field.required is False
    assert field.default is None

    assert field.minimum is None
    assert field.maximum is None


def test_custom_values():
    field = IntegerField(
        name="number",
        label="Custom Number",
        required=True,
        default=0,
        help_text="Displays numbers",
        maximum=255,
        minimum=5,
    )

    assert field.label == "Custom Number"

    assert field.required is True
    assert field.default == 0

    assert field.help_text == "Displays numbers"

    assert field.maximum == 255
    assert field.minimum == 5


# ============================================================================
# to_python
# ============================================================================


def test_to_python_returns_none():
    field = IntegerField(name="number")

    assert field.to_python(None) is None


def test_to_python_converts_to_number():
    field = IntegerField(name="number")

    assert field.to_python("123") == 123


# ============================================================================
# Validation
# ============================================================================


def test_validate_accepts_valid_number():
    field = IntegerField(
        name="number",
        minimum=3,
        maximum=10,
    )

    field.validate(5)


def test_validate_min_length():
    field = IntegerField(
        name="number",
        minimum=5,
    )

    with pytest.raises(FieldValidationError):
        field.validate(0)


def test_validate_max_length():
    field = IntegerField(
        name="number",
        maximum=5,
    )

    with pytest.raises(FieldValidationError):
        field.validate(10)


def test_validate_none_when_not_required():
    field = IntegerField(name="number")

    field.validate(None)


def test_validate_required():
    field = IntegerField(
        name="number",
        required=True,
    )

    with pytest.raises(FieldValidationError):
        field.validate(None)
