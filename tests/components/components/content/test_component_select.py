"""
Tests for the built-in Select component.
"""

import pytest

from mcms.components.components.form import SELECT
from mcms.content.exceptions import FieldValidationError


def test_select_has_expected_identifier() -> None:
    """
    The Select component should expose its stable identifier.
    """
    assert SELECT.metadata.identifier == "select"


def test_select_has_expected_label() -> None:
    """
    The Select component should expose its human-readable label.
    """
    assert SELECT.metadata.label == "Select"


def test_select_uses_select_html_tag() -> None:
    """
    The Select component should render as a select element.
    """
    assert SELECT.html_tag == "select"


def test_select_has_no_content_field() -> None:
    """
    Select content is represented by child RenderNodes.
    """
    assert SELECT.content_field is None


def test_select_defines_all_expected_fields() -> None:
    """
    The Select component should define all supported select fields.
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
        "name",
        "autocomplete",
        "multiple",
        "required",
        "disabled",
        "autofocus",
        "size",
        "form",
    }

    assert set(SELECT.fields) == expected_fields


def test_select_maps_expected_attributes() -> None:
    """
    Select fields should map to their corresponding HTML attributes.
    """
    expected_attributes = {
        "id": "id",
        "data-mcms-plugin": "plugin",
        "data-mcms-plugin-options": "plugin_options",
        "name": "name",
        "autocomplete": "autocomplete",
        "multiple": "multiple",
        "required": "required",
        "disabled": "disabled",
        "autofocus": "autofocus",
        "size": "size",
        "form": "form",
    }

    assert SELECT.attribute_fields == expected_attributes


def test_select_boolean_attributes_use_boolean_fields() -> None:
    """
    Boolean select attributes should use BooleanField.
    """
    boolean_fields = {
        "multiple",
        "required",
        "disabled",
        "autofocus",
    }

    for field_name in boolean_fields:
        assert SELECT.fields[field_name].python_type is bool


def test_select_size_uses_integer_field() -> None:
    """
    The size attribute should use an IntegerField.
    """
    assert SELECT.fields["size"].python_type is int


def test_select_size_allows_none() -> None:
    """
    Size is optional.
    """
    SELECT.fields["size"].validate(None)


def test_select_size_accepts_integer() -> None:
    """
    Size should accept integers.
    """
    SELECT.fields["size"].validate(5)


def test_select_size_rejects_non_integer() -> None:
    """
    Size should reject non-integer values.
    """
    with pytest.raises(FieldValidationError):
        SELECT.fields["size"].validate("5")
