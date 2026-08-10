"""
Tests for the built-in ListItem component.
"""

import pytest

from mcms_components.components.content import LIST_ITEM
from mcms_content.exceptions import FieldValidationError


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


def test_list_item_defines_value_field() -> None:
    """
    The ListItem component should define a required value field.
    """
    assert "value" in LIST_ITEM.fields

    field = LIST_ITEM.fields["value"]

    assert field.name == "value"
    assert field.required is True


def test_list_item_uses_value_as_content_field() -> None:
    """
    The value field should provide the item's textual content.
    """
    assert LIST_ITEM.content_field == "value"


def test_list_item_value_accepts_strings() -> None:
    """
    The value field should accept string values.
    """
    LIST_ITEM.fields["value"].validate("First item")


def test_list_item_value_rejects_non_strings() -> None:
    """
    The value field should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        LIST_ITEM.fields["value"].validate(123)


def test_list_item_value_rejects_missing_value() -> None:
    """
    The required value field should reject None.
    """
    with pytest.raises(FieldValidationError):
        LIST_ITEM.fields["value"].validate(None)