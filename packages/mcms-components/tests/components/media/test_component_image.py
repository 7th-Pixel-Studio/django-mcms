"""
Tests for the built-in Image component.
"""

import pytest

from mcms_components.components.media import IMAGE
from mcms_content.exceptions import FieldValidationError


def test_image_has_expected_identifier() -> None:
    """
    The Image component should expose its stable identifier.
    """
    assert IMAGE.metadata.identifier == "image"


def test_image_has_expected_label() -> None:
    """
    The Image component should expose its human-readable label.
    """
    assert IMAGE.metadata.label == "Image"


def test_image_uses_img_html_tag() -> None:
    """
    The Image component should render as an img element.
    """
    assert IMAGE.html_tag == "img"


def test_image_defines_src_field() -> None:
    """
    The Image component should define a required src field.
    """
    assert "src" in IMAGE.fields

    field = IMAGE.fields["src"]

    assert field.name == "src"
    assert field.required is True


def test_image_defines_alt_field() -> None:
    """
    The Image component should define a required alt field.
    """
    assert "alt" in IMAGE.fields

    field = IMAGE.fields["alt"]

    assert field.name == "alt"
    assert field.required is True


def test_image_maps_src_field_to_src_attribute() -> None:
    """
    The src field should populate the HTML src attribute.
    """
    assert IMAGE.attribute_fields["src"] == "src"


def test_image_maps_alt_field_to_alt_attribute() -> None:
    """
    The alt field should populate the HTML alt attribute.
    """
    assert IMAGE.attribute_fields["alt"] == "alt"


def test_image_has_no_content_field() -> None:
    """
    The Image component should not define a content field.

    The img element is a void HTML element and therefore does not
    contain textual content.
    """
    assert IMAGE.content_field is None


def test_image_src_field_accepts_strings() -> None:
    """
    The Image component's src field should accept string values.
    """
    field = IMAGE.fields["src"]

    field.validate("/media/example.jpg")


def test_image_src_field_rejects_non_strings() -> None:
    """
    The Image component's src field should reject non-string values.
    """
    field = IMAGE.fields["src"]

    with pytest.raises(FieldValidationError):
        field.validate(123)


def test_image_src_field_rejects_missing_value() -> None:
    """
    The required src field should reject None.
    """
    field = IMAGE.fields["src"]

    with pytest.raises(FieldValidationError):
        field.validate(None)


def test_image_alt_field_accepts_strings() -> None:
    """
    The Image component's alt field should accept string values.
    """
    field = IMAGE.fields["alt"]

    field.validate("A church building")


def test_image_alt_field_rejects_non_strings() -> None:
    """
    The Image component's alt field should reject non-string values.
    """
    field = IMAGE.fields["alt"]

    with pytest.raises(FieldValidationError):
        field.validate(123)


def test_image_alt_field_rejects_missing_value() -> None:
    """
    The required alt field should reject None.
    """
    field = IMAGE.fields["alt"]

    with pytest.raises(FieldValidationError):
        field.validate(None)
