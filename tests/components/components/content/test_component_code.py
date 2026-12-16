"""
Tests for the built-in Code component.
"""

import pytest

from mcms.components.components.content import CODE
from mcms.content.exceptions import FieldValidationError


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


def test_code_defines_content_field() -> None:
    """
    The Code component should define a required content field.
    """
    assert "content" in CODE.fields

    field = CODE.fields["content"]

    assert field.name == "content"
    assert field.required is True


def test_code_uses_content_as_content_field() -> None:
    """
    The content field should provide the code content.
    """
    assert CODE.content_field == "content"


def test_code_content_accepts_strings() -> None:
    """
    The content field should accept string values.
    """
    CODE.fields["content"].validate("print('Hello')")


def test_code_content_rejects_non_strings() -> None:
    """
    The content field should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        CODE.fields["content"].validate(123)


def test_code_content_rejects_missing_value() -> None:
    """
    The required content field should reject None.
    """
    with pytest.raises(FieldValidationError):
        CODE.fields["content"].validate(None)
