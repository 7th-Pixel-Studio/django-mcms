"""
Tests for the built-in Link component.
"""

import pytest

from mcms_components.components.content import LINK
from mcms_content.exceptions import FieldValidationError


def test_link_has_expected_identifier() -> None:
    """
    The Link component should expose its stable identifier.
    """
    assert LINK.metadata.identifier == "link"


def test_link_has_expected_label() -> None:
    """
    The Link component should expose its human-readable label.
    """
    assert LINK.metadata.label == "Link"


def test_link_uses_anchor_html_tag() -> None:
    """
    The Link component should render as an anchor element.
    """
    assert LINK.html_tag == "a"


def test_link_defines_href_field() -> None:
    """
    The Link component should define a required href field.
    """
    assert "href" in LINK.fields

    field = LINK.fields["href"]

    assert field.name == "href"
    assert field.required is True


def test_link_defines_content_field() -> None:
    """
    The Link component should define a required content field.
    """
    assert "content" in LINK.fields

    field = LINK.fields["content"]

    assert field.name == "content"
    assert field.required is True


def test_link_maps_href_field_to_href_attribute() -> None:
    """
    The href field should populate the HTML href attribute.
    """
    assert LINK.attribute_fields["href"] == "href"


def test_link_uses_content_as_content_field() -> None:
    """
    The content field should provide the textual content of the link.
    """
    assert LINK.content_field == "content"


def test_link_href_field_accepts_valid_value() -> None:
    """
    The href field should accept a valid URL value.
    """
    field = LINK.fields["href"]

    field.validate("/about")


def test_link_href_field_rejects_missing_value() -> None:
    """
    The required href field should reject None.
    """
    field = LINK.fields["href"]

    with pytest.raises(FieldValidationError):
        field.validate(None)


def test_link_content_field_accepts_strings() -> None:
    """
    The content field should accept string values.
    """
    field = LINK.fields["content"]

    field.validate("About us")


def test_link_content_field_rejects_non_strings() -> None:
    """
    The content field should reject non-string values.
    """
    field = LINK.fields["content"]

    with pytest.raises(FieldValidationError):
        field.validate(123)


def test_link_content_field_rejects_missing_value() -> None:
    """
    The required content field should reject None.
    """
    field = LINK.fields["content"]

    with pytest.raises(FieldValidationError):
        field.validate(None)
