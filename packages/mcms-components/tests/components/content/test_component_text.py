"""
Tests for the built-in Text component.
"""

import pytest

from mcms_components.components.content import TEXT
from mcms_content.exceptions import FieldValidationError


def test_text_has_expected_identifier() -> None:
    """
    The Text component should expose its stable identifier.
    """
    assert TEXT.metadata.identifier == "text"


def test_text_has_expected_label() -> None:
    """
    The Text component should expose its human-readable label.
    """
    assert TEXT.metadata.label == "Text"


def test_text_is_a_fragment() -> None:
    """
    Text should not introduce an HTML element of its own.
    """
    assert TEXT.html_tag is None


def test_text_defines_content_field() -> None:
    """
    Text should define a required content field.
    """
    assert "content" in TEXT.fields

    field = TEXT.fields["content"]

    assert field.name == "content"
    assert field.required is True


def test_text_uses_content_as_content_field() -> None:
    """
    The content field should be used as the component's content field.
    """
    assert TEXT.content_field == "content"


def test_text_content_field_accepts_strings() -> None:
    """
    The Text component's content field should accept string values.
    """
    field = TEXT.fields["content"]

    field.validate("Hello, world!")


def test_text_content_field_rejects_non_strings() -> None:
    """
    The Text component's content field should reject non-string values.
    """
    field = TEXT.fields["content"]

    with pytest.raises(FieldValidationError):
        field.validate(123)


def test_text_content_field_rejects_missing_value() -> None:
    """
    The Text component's required content field should reject None.
    """
    field = TEXT.fields["content"]

    with pytest.raises(FieldValidationError):
        field.validate(None)
