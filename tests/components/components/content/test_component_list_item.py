"""
Tests for the built-in ListItem component.
"""

import pytest

from mcms.components.components.content import LIST_ITEM
from mcms.content.exceptions import FieldValidationError


def test_list_item_has_expected_identifier() -> None:
    """
    The ListItem component should expose its stable identifier.
    """
    assert LIST_ITEM.metadata.identifier == "list_item"


def test_list_item_has_expected_label() -> None:
    """
    The ListItem component should expose its human-readable label.
    """
    assert LIST_ITEM.metadata.label == "List Item"


def test_list_item_uses_li_html_tag() -> None:
    """
    The ListItem component should render as a li element.
    """
    assert LIST_ITEM.html_tag == "li"


def test_list_item_defines_content_field() -> None:
    """
    The ListItem component should define a required content field.
    """
    assert "content" in LIST_ITEM.fields

    field = LIST_ITEM.fields["content"]

    assert field.name == "content"
    assert field.required is False


def test_list_item_uses_content_as_content_field() -> None:
    """
    The content field should provide the item's textual content.
    """
    assert LIST_ITEM.content_field == "content"


def test_list_item_content_accepts_strings() -> None:
    """
    The content field should accept string values.
    """
    LIST_ITEM.fields["content"].validate("First item")


def test_list_item_content_rejects_non_strings() -> None:
    """
    The content field should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        LIST_ITEM.fields["content"].validate(123)
