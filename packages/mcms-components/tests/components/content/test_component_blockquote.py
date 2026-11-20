"""
Tests for the built-in Blockquote component.
"""

import pytest

from mcms_components.components.content import BLOCKQUOTE
from mcms_content.exceptions import FieldValidationError


def test_blockquote_has_expected_identifier() -> None:
    """
    The Blockquote component should expose its stable identifier.
    """
    assert BLOCKQUOTE.metadata.identifier == "blockquote"


def test_blockquote_has_expected_label() -> None:
    """
    The Blockquote component should expose its human-readable label.
    """
    assert BLOCKQUOTE.metadata.label == "Blockquote"


def test_blockquote_uses_blockquote_html_tag() -> None:
    """
    The Blockquote component should render as a blockquote element.
    """
    assert BLOCKQUOTE.html_tag == "blockquote"


def test_blockquote_defines_content_field() -> None:
    """
    The Blockquote component should define a required content field.
    """
    assert "content" in BLOCKQUOTE.fields

    field = BLOCKQUOTE.fields["content"]

    assert field.name == "content"
    assert field.required is True


def test_blockquote_uses_content_as_content_field() -> None:
    """
    The content field should provide the quotation's content.
    """
    assert BLOCKQUOTE.content_field == "content"


def test_blockquote_content_accepts_strings() -> None:
    """
    The content field should accept string values.
    """
    BLOCKQUOTE.fields["content"].validate("The quotation.")


def test_blockquote_content_rejects_non_strings() -> None:
    """
    The content field should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        BLOCKQUOTE.fields["content"].validate(123)


def test_blockquote_content_rejects_missing_value() -> None:
    """
    The required content field should reject None.
    """
    with pytest.raises(FieldValidationError):
        BLOCKQUOTE.fields["content"].validate(None)
