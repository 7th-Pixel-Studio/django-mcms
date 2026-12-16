import pytest

from mcms.core.exceptions import RegistryItemAlreadyRegisteredError
from mcms.design.styles.values.primitives.color import ColorValue
from mcms.design.styles.values.primitives.length import LengthValue
from mcms.design.tokens.registry import TokenRegistry
from mcms.design.tokens.token import Token
from mcms.design.units.length import LengthUnit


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
