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


def test_blockquote_defines_value_field() -> None:
    """
    The Blockquote component should define a required value field.
    """
    assert "value" in BLOCKQUOTE.fields

    field = BLOCKQUOTE.fields["value"]

    assert field.name == "value"
    assert field.required is True


def test_blockquote_uses_value_as_content_field() -> None:
    """
    The value field should provide the quotation's content.
    """
    assert BLOCKQUOTE.content_field == "value"


def test_blockquote_value_accepts_strings() -> None:
    """
    The value field should accept string values.
    """
    BLOCKQUOTE.fields["value"].validate("The quotation.")


def test_blockquote_value_rejects_non_strings() -> None:
    """
    The value field should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        BLOCKQUOTE.fields["value"].validate(123)


def test_blockquote_value_rejects_missing_value() -> None:
    """
    The required value field should reject None.
    """
    with pytest.raises(FieldValidationError):
        BLOCKQUOTE.fields["value"].validate(None)