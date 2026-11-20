import pytest

from mcms_design.exceptions import DesignValidationError
from mcms_design.styles.values.primitives.color import ColorValue
from mcms_design.tokens.token import Token
from mcms_design.styles.values.primitives.length import LengthValue
from mcms_design.units.length import LengthUnit
from mcms_design.styles.values.primitives.boolean import BooleanValue


def test_construct():
    token = Token(
        identifier="colors.primary",
        value=ColorValue("#2563EB"),
    )

    assert token.identifier == "colors.primary"
    assert isinstance(
        token.value,
        ColorValue,
    )


def test_construct_rejects_invalid_identifier():
    with pytest.raises(
        DesignValidationError,
    ):
        Token(
            identifier="colors..primary",
            value=ColorValue("#2563EB"),
        )


def test_construct_rejects_invalid_value():
    with pytest.raises(
        DesignValidationError,
    ):
        Token(
            identifier="colors.primary",
            value="#2563EB",
        )


def test_construct_accepts_number_value():
    token = Token(
        identifier="spacing.md",
        value=LengthValue(
            value=16,
            unit=LengthUnit.PX,
        ),
    )

    assert token.value.value == 16


def test_construct_accepts_boolean_value():
    token = Token(
        identifier="flags.rounded",
        value=BooleanValue(True),
    )

    assert token.value.value is True
