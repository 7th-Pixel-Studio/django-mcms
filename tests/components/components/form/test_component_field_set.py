"""
Tests for the built-in Fieldset component.
"""

import pytest

from mcms.components.components.form import FIELD_SET
from mcms.content.exceptions import FieldValidationError


def test_fieldset_has_expected_identifier() -> None:
    """
    The Fieldset component should expose its stable identifier.
    """
    assert FIELD_SET.metadata.identifier == "field_set"


def test_fieldset_has_expected_label() -> None:
    """
    The Fieldset component should expose its human-readable label.
    """
    assert FIELD_SET.metadata.label == "Field Set"


def test_fieldset_uses_fieldset_html_tag() -> None:
    """
    The Fieldset component should render as a fieldset element.
    """
    assert FIELD_SET.html_tag == "fieldset"


def test_fieldset_has_no_content_field() -> None:
    """
    Fieldset content is represented by child RenderNodes.
    """
    assert FIELD_SET.content_field is None


def test_fieldset_defines_expected_fields() -> None:
    """
    The Fieldset component should define its expected fields.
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
        "form",
        "disabled",
    }

    assert set(FIELD_SET.fields) == expected_fields


def test_fieldset_maps_expected_attributes() -> None:
    """
    Fieldset fields should map to their corresponding HTML attributes.
    """
    expected_attributes = {
        "id": "id",
        "data-mcms-plugin": "plugin",
        "data-mcms-plugin-options": "plugin_options",
        "form": "form",
        "disabled": "disabled",
    }

    assert FIELD_SET.attribute_fields == expected_attributes


def test_fieldset_form_is_optional() -> None:
    """
    The form attribute is optional.
    """
    FIELD_SET.fields["form"].validate(None)


def test_fieldset_form_accepts_string() -> None:
    """
    The form attribute should accept a form identifier.
    """
    FIELD_SET.fields["form"].validate("registration-form")


def test_fieldset_form_rejects_non_string() -> None:
    """
    The form attribute should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        FIELD_SET.fields["form"].validate(123)
