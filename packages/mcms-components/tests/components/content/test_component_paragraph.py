"""
Tests for the built-in Paragraph component.
"""

import pytest

from mcms_components.components.content import PARAGRAPH
from mcms_content.exceptions import FieldValidationError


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


def test_paragraph_defines_value_field() -> None:
    """
    The Paragraph component should define a required value field.
    """
    assert "value" in PARAGRAPH.fields

    field = PARAGRAPH.fields["value"]

    assert field.name == "value"
    assert field.required is True


def test_paragraph_uses_value_as_content_field() -> None:
    """
    The value field should provide the paragraph's textual content.
    """
    assert PARAGRAPH.content_field == "value"


def test_paragraph_value_accepts_strings() -> None:
    """
    The value field should accept string values.
    """
    field = PARAGRAPH.fields["value"]

    field.validate("This is a paragraph.")


def test_paragraph_value_rejects_non_strings() -> None:
    """
    The value field should reject non-string values.
    """
    field = PARAGRAPH.fields["value"]

    with pytest.raises(FieldValidationError):
        field.validate(123)


def test_paragraph_value_rejects_missing_value() -> None:
    """
    The required value field should reject None.
    """
    field = PARAGRAPH.fields["value"]

    with pytest.raises(FieldValidationError):
        field.validate(None)