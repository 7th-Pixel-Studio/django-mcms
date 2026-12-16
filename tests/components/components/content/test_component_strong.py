"""
Tests for the built-in Strong component.
"""

import pytest

from mcms.components.components.content import STRONG
from mcms.content.exceptions import FieldValidationError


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


def test_strong_defines_content_field() -> None:
    """
    The Strong component should define a required content field.
    """
    field = STRONG.fields["content"]

    assert field.required is True


def test_strong_uses_content_as_content_field() -> None:
    """
    The content field should provide the component content.
    """
    assert STRONG.content_field == "content"


def test_strong_content_accepts_strings() -> None:
    """
    The content field should accept strings.
    """
    STRONG.fields["content"].validate("Important")


def test_strong_content_rejects_non_strings() -> None:
    """
    The content field should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        STRONG.fields["content"].validate(123)


def test_strong_content_rejects_missing_value() -> None:
    """
    The required content field should reject None.
    """
    with pytest.raises(FieldValidationError):
        STRONG.fields["content"].validate(None)
