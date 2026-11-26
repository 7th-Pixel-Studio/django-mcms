import pytest

from mcms_design.tokens.registry import TokenRegistry
from mcms_design.tokens.token import Token
from mcms_design.styles.values.primitives.color import ColorValue
from mcms_design.units.length import LengthUnit
from mcms_design.styles.values.primitives.length import LengthValue
from mcms_core.exceptions import RegistryItemAlreadyRegisteredError


def test_register_token():
    registry = TokenRegistry()

    token = Token(
        identifier="colors.primary",
        value=ColorValue("#2563EB"),
    )

    registry.register_token(token)

    assert registry.get("colors.primary") is token


def test_register_uses_token_identifier():
    registry = TokenRegistry()

    token = Token(
        identifier="spacing.md",
        value=LengthValue(
            value=16,
            unit=LengthUnit.PX,
        ),
    )

    registry.register_token(token)

    assert "spacing.md" in registry


def test_register_duplicate_identifier_raises():
    registry = TokenRegistry()

    registry.register_token(
        Token(
            "colors.primary",
            ColorValue("#2563EB"),
        )
    )

    with pytest.raises(RegistryItemAlreadyRegisteredError):
        registry.register_token(
            Token(
                "colors.primary",
                ColorValue("#1D4ED8"),
            )
        )
