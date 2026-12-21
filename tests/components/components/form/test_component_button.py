"""
Tests for the built-in Button component.
"""

import pytest

from mcms.components.components.form import BUTTON
from mcms.content.exceptions import FieldValidationError


def test_button_has_expected_identifier() -> None:
    """
    The Button component should expose its stable identifier.
    """
    assert BUTTON.metadata.identifier == "button"


def test_button_has_expected_label() -> None:
    """
    The Button component should expose its human-readable label.
    """
    assert BUTTON.metadata.label == "Button"


def test_button_uses_button_html_tag() -> None:
    """
    The Button component should render as a button element.
    """
    assert BUTTON.html_tag == "button"


def test_button_uses_content_as_content_field() -> None:
    """
    The Button content should be rendered as element content.
    """
    assert BUTTON.content_field == "content"


def test_button_defines_expected_fields() -> None:
    """
    The Button component should define its global and
    component-specific fields.
    """
    expected_fields = {
        "id",
        "no_translate",
        "motion",
        "motion_trigger",
        "motion_duration",
        "motion_delay",
        "access",
        "access_groups",
        "access_field",
        "access_operator",
        "access_value",
        "plugin",
        "plugin_options",
        "variant",
        "content",
        "type",
        "disabled",
        "data-mcms-popup-key",
        "data-mcms-popup-type",
        "data-mcms-popup-close-key",
        "form",
        "formaction",
        "formenctype",
        "formmethod",
        "formnovalidate",
        "formtarget",
    }

    assert set(BUTTON.fields) == expected_fields


def test_button_maps_expected_attributes() -> None:
    """
    Button fields should map to their corresponding HTML attributes.
    """
    expected_attributes = {
        "id": "id",
        "data-mcms-plugin": "plugin",
        "data-mcms-plugin-options": "plugin_options",
        "type": "type",
        "disabled": "disabled",
        "data-mcms-popup-key": "data-mcms-popup-key",
        "data-mcms-popup-type": "data-mcms-popup-type",
        "data-mcms-popup-close-key": "data-mcms-popup-close-key",
        "form": "form",
        "formaction": "formaction",
        "formenctype": "formenctype",
        "formmethod": "formmethod",
        "formnovalidate": "formnovalidate",
        "formtarget": "formtarget",
    }

    assert BUTTON.attribute_fields == expected_attributes


def test_button_content_is_required() -> None:
    """
    The Button content should be required.
    """
    assert BUTTON.fields["content"].required is True


def test_button_content_accepts_string() -> None:
    """
    The Button content should accept strings.
    """
    BUTTON.fields["content"].validate("Submit")


def test_button_content_rejects_non_string() -> None:
    """
    The Button content should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        BUTTON.fields["content"].validate(123)


def test_button_content_rejects_none() -> None:
    """
    The required Button content should reject None.
    """
    with pytest.raises(FieldValidationError):
        BUTTON.fields["content"].validate(None)


def test_button_accepts_supported_types() -> None:
    """
    The Button type should accept all supported button types.
    """
    for value in ("button", "submit", "reset"):
        BUTTON.fields["type"].validate(value)


def test_button_rejects_invalid_type() -> None:
    """
    The Button type should reject unsupported values.
    """
    with pytest.raises(FieldValidationError):
        BUTTON.fields["type"].validate("invalid")


def test_button_type_defaults_to_button() -> None:
    """
    A Button should default to the neutral button type.
    """
    assert BUTTON.fields["type"].default == "button"


def test_button_boolean_attributes_use_boolean_fields() -> None:
    """
    Boolean button attributes should use BooleanField.
    """
    boolean_fields = {
        "disabled",
        "formnovalidate",
    }

    for field_name in boolean_fields:
        assert BUTTON.fields[field_name].python_type is bool


def test_button_accepts_supported_form_methods() -> None:
    """
    The formmethod attribute should accept supported values.
    """
    for value in ("get", "post", "dialog"):
        BUTTON.fields["formmethod"].validate(value)


def test_button_rejects_invalid_form_method() -> None:
    """
    The formmethod attribute should reject unsupported values.
    """
    with pytest.raises(FieldValidationError):
        BUTTON.fields["formmethod"].validate("put")
