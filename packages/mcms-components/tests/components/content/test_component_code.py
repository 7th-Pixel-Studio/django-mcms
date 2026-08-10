"""
Tests for the built-in Code component.
"""

import pytest

from mcms_components.components.content import CODE
from mcms_content.exceptions import FieldValidationError


def test_code_has_expected_identifier() -> None:
    """
    The Code component should expose its stable identifier.
    """
    assert CODE.metadata.identifier == "code"


def test_code_has_expected_label() -> None:
    """
    The Code component should expose its human-readable label.
    """
    assert CODE.metadata.label == "Code"


def test_code_uses_code_html_tag() -> None:
    """
    The Code component should render as a code element.
    """
    assert CODE.html_tag == "code"


def test_code_defines_value_field() -> None:
    """
    The Code component should define a required value field.
    """
    assert "value" in CODE.fields

    field = CODE.fields["value"]

    assert field.name == "value"
    assert field.required is True


def test_code_uses_value_as_content_field() -> None:
    """
    The value field should provide the code content.
    """
    assert CODE.content_field == "value"


def test_code_value_accepts_strings() -> None:
    """
    The value field should accept string values.
    """
    CODE.fields["value"].validate("print('Hello')")


def test_code_value_rejects_non_strings() -> None:
    """
    The value field should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        CODE.fields["value"].validate(123)


def test_code_value_rejects_missing_value() -> None:
    """
    The required value field should reject None.
    """
    with pytest.raises(FieldValidationError):
        CODE.fields["value"].validate(None)