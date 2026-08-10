"""
Tests for the built-in Input component.
"""

import pytest

from mcms_components.components.form import INPUT
from mcms_content.exceptions import FieldValidationError


def test_input_has_expected_identifier() -> None:
    """
    The Input component should expose its stable identifier.
    """
    assert INPUT.metadata.identifier == "input"


def test_input_has_expected_label() -> None:
    """
    The Input component should expose its human-readable label.
    """
    assert INPUT.metadata.label == "Input"


def test_input_uses_input_html_tag() -> None:
    """
    The Input component should render as an input element.
    """
    assert INPUT.html_tag == "input"


def test_input_has_no_content_field() -> None:
    """
    Input is a void element and therefore has no content field.
    """
    assert INPUT.content_field is None

def test_input_defines_all_expected_fields() -> None:
    """
    The Input component should define all supported input-specific
    fields.
    """
    expected_fields = {
        # Core
        "type",
        "name",
        "value",
        "placeholder",

        # Validation
        "required",
        "pattern",
        "min",
        "max",
        "step",
        "minlength",
        "maxlength",

        # Behaviour
        "disabled",
        "readonly",
        "multiple",
        "autofocus",
        "autocomplete",
        "list",
        "checked",

        # Form association
        "form",
        "formaction",
        "formenctype",
        "formmethod",
        "formnovalidate",
        "formtarget",

        # File
        "accept",
        "capture",

        # Image
        "alt",
        "src",
        "height",
        "width",

        # Miscellaneous
        "id",
        "dirname",
        "size",
        "enterkeyhint",
    }

    assert set(INPUT.fields) == expected_fields

def test_input_accepts_supported_types() -> None:
    """
    The Input type field should accept every supported HTML input
    type.
    """
    supported_types = {
        "text",
        "search",
        "email",
        "tel",
        "url",
        "password",
        "number",
        "range",
        "date",
        "month",
        "week",
        "time",
        "datetime-local",
        "color",
        "checkbox",
        "radio",
        "file",
        "hidden",
        "button",
        "submit",
        "reset",
        "image",
    }

    for input_type in supported_types:
        INPUT.fields["type"].validate(input_type)

def test_input_maps_all_fields_to_html_attributes() -> None:
    """
    Every Input field should be mapped to its corresponding HTML
    attribute.
    """
    expected_attributes = {
        "type": "type",
        "name": "name",
        "value": "value",
        "placeholder": "placeholder",
        "required": "required",
        "pattern": "pattern",
        "min": "min",
        "max": "max",
        "step": "step",
        "minlength": "minlength",
        "maxlength": "maxlength",
        "disabled": "disabled",
        "readonly": "readonly",
        "multiple": "multiple",
        "autofocus": "autofocus",
        "autocomplete": "autocomplete",
        "list": "list",
        "checked": "checked",
        "form": "form",
        "formaction": "formaction",
        "formenctype": "formenctype",
        "formmethod": "formmethod",
        "formnovalidate": "formnovalidate",
        "formtarget": "formtarget",
        "accept": "accept",
        "capture": "capture",
        "alt": "alt",
        "src": "src",
        "height": "height",
        "width": "width",
        "id": "id",
        "dirname": "dirname",
        "size": "size",
        "enterkeyhint": "enterkeyhint",
    }

    assert INPUT.attribute_fields == expected_attributes

def test_input_maps_all_fields_to_html_attributes() -> None:
    """
    Every Input field should be mapped to its corresponding HTML
    attribute.
    """
    expected_attributes = {
        "type": "type",
        "name": "name",
        "value": "value",
        "placeholder": "placeholder",
        "required": "required",
        "pattern": "pattern",
        "min": "min",
        "max": "max",
        "step": "step",
        "minlength": "minlength",
        "maxlength": "maxlength",
        "disabled": "disabled",
        "readonly": "readonly",
        "multiple": "multiple",
        "autofocus": "autofocus",
        "autocomplete": "autocomplete",
        "list": "list",
        "checked": "checked",
        "form": "form",
        "formaction": "formaction",
        "formenctype": "formenctype",
        "formmethod": "formmethod",
        "formnovalidate": "formnovalidate",
        "formtarget": "formtarget",
        "accept": "accept",
        "capture": "capture",
        "alt": "alt",
        "src": "src",
        "height": "height",
        "width": "width",
        "id": "id",
        "dirname": "dirname",
        "size": "size",
        "enterkeyhint": "enterkeyhint",
    }

    assert INPUT.attribute_fields == expected_attributes

def test_input_accepts_supported_types() -> None:
    """
    The Input type field should accept every supported HTML input
    type.
    """
    supported_types = {
        "text",
        "search",
        "email",
        "tel",
        "url",
        "password",
        "number",
        "range",
        "date",
        "month",
        "week",
        "time",
        "datetime-local",
        "color",
        "checkbox",
        "radio",
        "file",
        "hidden",
        "button",
        "submit",
        "reset",
        "image",
    }

    for input_type in supported_types:
        INPUT.fields["type"].validate(input_type)

def test_input_rejects_invalid_type() -> None:
    """
    The Input type field should reject unsupported input types.
    """
    with pytest.raises(FieldValidationError):
        INPUT.fields["type"].validate("invalid")

def test_input_rejects_invalid_type() -> None:
    """
    The Input type field should reject unsupported input types.
    """
    with pytest.raises(FieldValidationError):
        INPUT.fields["type"].validate("invalid")

def test_input_boolean_attributes_have_boolean_fields() -> None:
    """
    Boolean input attributes should use BooleanField.
    """
    boolean_fields = {
        "required",
        "disabled",
        "readonly",
        "multiple",
        "autofocus",
        "checked",
        "formnovalidate",
    }

    for field_name in boolean_fields:
        assert INPUT.fields[field_name].python_type is bool

def test_input_optional_attributes_allow_none() -> None:
    """
    Optional input attributes should allow None.
    """
    optional_fields = {
        "name",
        "value",
        "placeholder",
        "pattern",
        "min",
        "max",
        "step",
        "minlength",
        "maxlength",
        "autocomplete",
        "list",
        "form",
        "formaction",
        "formenctype",
        "formmethod",
        "formtarget",
        "accept",
        "capture",
        "alt",
        "src",
        "height",
        "width",
        "id",
        "dirname",
        "size",
        "enterkeyhint",
    }

    for field_name in optional_fields:
        INPUT.fields[field_name].validate(None)