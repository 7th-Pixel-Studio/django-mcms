"""
Tests for the built-in Meter component.
"""

import pytest

from mcms.components.components.form import METER
from mcms.content.exceptions import FieldValidationError


def test_meter_has_expected_identifier() -> None:
    """
    The Meter component should expose its stable identifier.
    """
    assert METER.metadata.identifier == "meter"


def test_meter_has_expected_label() -> None:
    """
    The Meter component should expose its human-readable label.
    """
    assert METER.metadata.label == "Meter"


def test_meter_uses_meter_html_tag() -> None:
    """
    The Meter component should render as a meter element.
    """
    assert METER.html_tag == "meter"


def test_meter_uses_label_as_content_field() -> None:
    """
    The Meter label should be rendered as element content.
    """
    assert METER.content_field == "label"


def test_meter_defines_expected_fields() -> None:
    """
    The Meter component should define its global and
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
        "value",
        "min",
        "max",
        "low",
        "high",
        "optimum",
        "label",
    }

    assert set(METER.fields) == expected_fields


def test_meter_maps_expected_attributes() -> None:
    """
    Meter fields should map to their corresponding HTML attributes.
    """
    expected_attributes = {
        "id": "id",
        "data-mcms-plugin": "plugin",
        "data-mcms-plugin-options": "plugin_options",
        "value": "value",
        "min": "min",
        "max": "max",
        "low": "low",
        "high": "high",
        "optimum": "optimum",
    }

    assert METER.attribute_fields == expected_attributes


def test_meter_value_is_required() -> None:
    """
    The Meter value should be required.
    """
    assert METER.fields["value"].required is True


def test_meter_value_accepts_integer() -> None:
    """
    The Meter value should accept integers.
    """
    METER.fields["value"].validate(75)


def test_meter_value_rejects_non_integer() -> None:
    """
    The Meter value should reject non-integer values.
    """
    with pytest.raises(FieldValidationError):
        METER.fields["value"].validate("75")


def test_meter_value_rejects_none() -> None:
    """
    The required Meter value should reject None.
    """
    with pytest.raises(FieldValidationError):
        METER.fields["value"].validate(None)


def test_meter_optional_values_allow_none() -> None:
    """
    Optional measurement attributes should allow None.
    """
    for field_name in (
        "min",
        "max",
        "low",
        "high",
        "optimum",
    ):
        METER.fields[field_name].validate(None)


def test_meter_label_allows_none() -> None:
    """
    The fallback label is optional.
    """
    METER.fields["label"].validate(None)
