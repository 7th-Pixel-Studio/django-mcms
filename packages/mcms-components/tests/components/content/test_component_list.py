"""
Tests for the built-in List component.
"""

import pytest

from mcms_components.components.content import LIST
from mcms_components.html import HTMLTagMap
from mcms_content.exceptions import FieldValidationError


def test_list_has_expected_identifier() -> None:
    """
    The List component should expose its stable identifier.
    """
    assert LIST.metadata.identifier == "list"


def test_list_has_expected_label() -> None:
    """
    The List component should expose its human-readable label.
    """
    assert LIST.metadata.label == "List"


def test_list_uses_html_tag_map() -> None:
    """
    The List component should use an HTMLTagMap.
    """
    assert isinstance(LIST.html_tag, HTMLTagMap)


def test_list_uses_type_field_for_html_tag() -> None:
    """
    The List component should resolve its HTML tag from the type field.
    """
    assert isinstance(LIST.html_tag, HTMLTagMap)

    assert LIST.html_tag.field == "type"


def test_list_resolves_unordered_type_to_ul() -> None:
    """
    An unordered list should render as a ul element.
    """
    assert (
        LIST.resolve_html_tag(
            {"type": "unordered"},
        )
        == "ul"
    )


def test_list_resolves_ordered_type_to_ol() -> None:
    """
    An ordered list should render as an ol element.
    """
    assert (
        LIST.resolve_html_tag(
            {"type": "ordered"},
        )
        == "ol"
    )


def test_list_defines_type_field() -> None:
    """
    The List component should define a type field.
    """
    assert "type" in LIST.fields

    field = LIST.fields["type"]

    assert field.name == "type"


def test_list_defaults_to_unordered() -> None:
    """
    The List component should default to an unordered list.
    """
    assert LIST.fields["type"].default == "unordered"


def test_list_accepts_unordered_type() -> None:
    """
    The type field should accept unordered.
    """
    LIST.fields["type"].validate("unordered")


def test_list_accepts_ordered_type() -> None:
    """
    The type field should accept ordered.
    """
    LIST.fields["type"].validate("ordered")


def test_list_rejects_invalid_type() -> None:
    """
    The type field should reject unsupported list types.
    """
    with pytest.raises(FieldValidationError):
        LIST.fields["type"].validate("invalid")


def test_list_has_no_content_field() -> None:
    """
    The List component should not define a textual content field.

    List content is represented by child RenderNodes.
    """
    assert LIST.content_field is None
