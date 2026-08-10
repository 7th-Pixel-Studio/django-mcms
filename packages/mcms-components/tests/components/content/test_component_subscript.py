"""
Tests for the built-in Subscript component.
"""

import pytest

from mcms_components.components.content import SUBSCRIPT
from mcms_content.exceptions import FieldValidationError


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


def test_subscript_uses_value_as_content_field() -> None:
    """
    The value field should provide the component content.
    """
    assert SUBSCRIPT.content_field == "value"


def test_subscript_value_accepts_strings() -> None:
    """
    The value field should accept strings.
    """
    SUBSCRIPT.fields["value"].validate("2")


def test_subscript_value_rejects_non_strings() -> None:
    """
    The value field should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        SUBSCRIPT.fields["value"].validate(2)


def test_subscript_value_rejects_missing_value() -> None:
    """
    The required value field should reject None.
    """
    with pytest.raises(FieldValidationError):
        SUBSCRIPT.fields["value"].validate(None)