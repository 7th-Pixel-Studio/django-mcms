"""
Tests for the built-in Subscript component.
"""

import pytest

from mcms.components.components.content import SUBSCRIPT
from mcms.content.exceptions import FieldValidationError


def test_subscript_has_expected_identifier() -> None:
    """
    The Subscript component should expose its stable identifier.
    """
    assert SUBSCRIPT.metadata.identifier == "subscript"


def test_subscript_has_expected_label() -> None:
    """
    The Subscript component should expose its human-readable label.
    """
    assert SUBSCRIPT.metadata.label == "Subscript"


def test_subscript_uses_sub_html_tag() -> None:
    """
    The Subscript component should render as a sub element.
    """
    assert SUBSCRIPT.html_tag == "sub"


def test_subscript_uses_content_as_content_field() -> None:
    """
    The content field should provide the component content.
    """
    assert SUBSCRIPT.content_field == "content"


def test_subscript_content_accepts_strings() -> None:
    """
    The content field should accept strings.
    """
    SUBSCRIPT.fields["content"].validate("2")


def test_subscript_content_rejects_non_strings() -> None:
    """
    The content field should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        SUBSCRIPT.fields["content"].validate(2)


def test_subscript_content_rejects_missing_value() -> None:
    """
    The required content field should reject None.
    """
    with pytest.raises(FieldValidationError):
        SUBSCRIPT.fields["content"].validate(None)
