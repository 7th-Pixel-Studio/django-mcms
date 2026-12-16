"""
Tests for the built-in Paragraph component.
"""

import pytest

from mcms.components.components.content import PARAGRAPH
from mcms.content.exceptions import FieldValidationError


def test_paragraph_has_expected_identifier() -> None:
    """
    The Paragraph component should expose its stable identifier.
    """
    assert PARAGRAPH.metadata.identifier == "paragraph"


def test_paragraph_has_expected_label() -> None:
    """
    The Paragraph component should expose its human-readable label.
    """
    assert PARAGRAPH.metadata.label == "Paragraph"


def test_paragraph_uses_p_html_tag() -> None:
    """
    The Paragraph component should render as a p element.
    """
    assert PARAGRAPH.html_tag == "p"


def test_paragraph_defines_content_field() -> None:
    """
    The Paragraph component should define a required content field.
    """
    assert "content" in PARAGRAPH.fields

    field = PARAGRAPH.fields["content"]

    assert field.name == "content"
    assert field.required is True


def test_paragraph_uses_content_as_content_field() -> None:
    """
    The content field should provide the paragraph's textual content.
    """
    assert PARAGRAPH.content_field == "content"


def test_paragraph_content_accepts_strings() -> None:
    """
    The content field should accept string values.
    """
    field = PARAGRAPH.fields["content"]

    field.validate("This is a paragraph.")


def test_paragraph_content_rejects_non_strings() -> None:
    """
    The content field should reject non-string values.
    """
    field = PARAGRAPH.fields["content"]

    with pytest.raises(FieldValidationError):
        field.validate(123)


def test_paragraph_content_rejects_missing_value() -> None:
    """
    The required content field should reject None.
    """
    field = PARAGRAPH.fields["content"]

    with pytest.raises(FieldValidationError):
        field.validate(None)
