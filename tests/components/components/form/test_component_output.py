"""
Tests for the built-in Output component.
"""

import pytest

from mcms.components.components.form import OUTPUT
from mcms.content.exceptions import FieldValidationError


def test_output_has_expected_identifier() -> None:
    """
    The Output component should expose its stable identifier.
    """
    assert OUTPUT.metadata.identifier == "output"


def test_output_has_expected_label() -> None:
    """
    The Output component should expose its human-readable label.
    """
    assert OUTPUT.metadata.label == "Output"


def test_output_uses_output_html_tag() -> None:
    """
    The Output component should render as an output element.
    """
    assert OUTPUT.html_tag == "output"


def test_output_uses_content_as_content_field() -> None:
    """
    The Output content should be rendered as element content.
    """
    assert OUTPUT.content_field == "content"


def test_output_defines_expected_fields() -> None:
    """
    The Output component should define its global and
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
        "content",
        "for",
        "name",
    }

    assert set(OUTPUT.fields) == expected_fields


def test_output_maps_expected_attributes() -> None:
    """
    Output fields should map to their corresponding HTML attributes.
    """
    expected_attributes = {
        "id": "id",
        "data-mcms-plugin": "plugin",
        "data-mcms-plugin-options": "plugin_options",
        "for": "for",
        "name": "name",
    }

    assert OUTPUT.attribute_fields == expected_attributes


def test_output_content_is_required() -> None:
    """
    The Output content should be required.
    """
    assert OUTPUT.fields["content"].required is True


def test_output_content_accepts_string() -> None:
    """
    The Output content should accept strings.
    """
    OUTPUT.fields["content"].validate("125")


def test_output_content_rejects_non_string() -> None:
    """
    The Output content should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        OUTPUT.fields["content"].validate(125)


def test_output_content_rejects_none() -> None:
    """
    The required Output content should reject None.
    """
    with pytest.raises(FieldValidationError):
        OUTPUT.fields["content"].validate(None)


def test_output_for_is_optional() -> None:
    """
    The for attribute is optional.
    """
    OUTPUT.fields["for"].validate(None)


def test_output_name_is_optional() -> None:
    """
    The name attribute is optional.
    """
    OUTPUT.fields["name"].validate(None)
