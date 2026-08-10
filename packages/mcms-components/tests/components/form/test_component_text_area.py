"""
Tests for the built-in Textarea component.
"""

import pytest

from mcms_components.components.form import TEXT_AREA
from mcms_content.exceptions import FieldValidationError


def test_textarea_has_expected_identifier() -> None:
    """
    The Textarea component should expose its stable identifier.
    """
    assert TEXT_AREA.metadata.identifier == "textarea"


def test_textarea_has_expected_label() -> None:
    """
    The Textarea component should expose its human-readable label.
    """
    assert TEXT_AREA.metadata.label == "Textarea"


def test_textarea_uses_textarea_html_tag() -> None:
    """
    The Textarea component should render as a textarea element.
    """
    assert TEXT_AREA.html_tag == "textarea"


def test_textarea_uses_value_as_content_field() -> None:
    """
    The textarea value should be rendered as element content.
    """
    assert TEXT_AREA.content_field == "value"


def test_textarea_value_is_not_an_html_attribute() -> None:
    """
    The textarea value should not be rendered as a value attribute.
    """
    assert "value" not in TEXT_AREA.attribute_fields

def test_textarea_defines_all_expected_fields() -> None:
    """
    The Textarea component should define all supported textarea fields.
    """
    expected_fields = {
        "id",
        "value",
        "name",
        "placeholder",
        "autocomplete",
        "dirname",
        "required",
        "minlength",
        "maxlength",
        "disabled",
        "readonly",
        "autofocus",
        "wrap",
        "rows",
        "cols",
        "form",
    }

    assert set(TEXT_AREA.fields) == expected_fields

def test_textarea_maps_expected_attributes() -> None:
    """
    Textarea attributes should map to their corresponding HTML
    attributes.
    """
    expected_attributes = {
        "id": "id",
        "name": "name",
        "placeholder": "placeholder",
        "autocomplete": "autocomplete",
        "dirname": "dirname",
        "required": "required",
        "minlength": "minlength",
        "maxlength": "maxlength",
        "disabled": "disabled",
        "readonly": "readonly",
        "autofocus": "autofocus",
        "wrap": "wrap",
        "rows": "rows",
        "cols": "cols",
        "form": "form",
    }

    assert TEXT_AREA.attribute_fields == expected_attributes

def test_textarea_value_accepts_strings() -> None:
    """
    The textarea value should accept strings.
    """
    TEXT_AREA.fields["value"].validate("Message content")


def test_textarea_value_allows_none() -> None:
    """
    An empty textarea should be allowed.
    """
    TEXT_AREA.fields["value"].validate(None)


def test_textarea_value_rejects_non_strings() -> None:
    """
    The textarea value should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        TEXT_AREA.fields["value"].validate(123)

def test_textarea_boolean_attributes_use_boolean_fields() -> None:
    """
    Boolean textarea attributes should use BooleanField.
    """
    boolean_fields = {
        "required",
        "disabled",
        "readonly",
        "autofocus",
    }

    for field_name in boolean_fields:
        assert TEXT_AREA.fields[field_name].python_type is bool

def test_textarea_numeric_attributes_use_integer_fields() -> None:
    """
    Numeric textarea attributes should use IntegerField.
    """
    integer_fields = {
        "minlength",
        "maxlength",
        "rows",
        "cols",
    }

    for field_name in integer_fields:
        assert TEXT_AREA.fields[field_name].python_type is int