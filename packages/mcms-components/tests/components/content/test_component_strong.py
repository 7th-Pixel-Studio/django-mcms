"""
Tests for the built-in Strong component.
"""

import pytest

from mcms_components.components.content import STRONG
from mcms_content.exceptions import FieldValidationError


def test_strong_has_expected_identifier() -> None:
    """
    The Strong component should expose its stable identifier.
    """
    assert STRONG.metadata.identifier == "strong"


def test_strong_has_expected_label() -> None:
    """
    The Strong component should expose its human-readable label.
    """
    assert STRONG.metadata.label == "Strong"


def test_strong_uses_strong_html_tag() -> None:
    """
    The Strong component should render as a strong element.
    """
    assert STRONG.html_tag == "strong"


def test_strong_defines_value_field() -> None:
    """
    The Strong component should define a required value field.
    """
    field = STRONG.fields["value"]

    assert field.required is True


def test_strong_uses_value_as_content_field() -> None:
    """
    The value field should provide the component content.
    """
    assert STRONG.content_field == "value"


def test_strong_value_accepts_strings() -> None:
    """
    The value field should accept strings.
    """
    STRONG.fields["value"].validate("Important")


def test_strong_value_rejects_non_strings() -> None:
    """
    The value field should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        STRONG.fields["value"].validate(123)


def test_strong_value_rejects_missing_value() -> None:
    """
    The required value field should reject None.
    """
    with pytest.raises(FieldValidationError):
        STRONG.fields["value"].validate(None)