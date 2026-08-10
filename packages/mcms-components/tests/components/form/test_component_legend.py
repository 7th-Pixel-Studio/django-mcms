"""
Tests for the built-in Legend component.
"""

import pytest

from mcms_components.components.form import LEGEND
from mcms_content.exceptions import FieldValidationError


def test_legend_has_expected_identifier() -> None:
    """
    The Legend component should expose its stable identifier.
    """
    assert LEGEND.metadata.identifier == "legend"


def test_legend_has_expected_label() -> None:
    """
    The Legend component should expose its human-readable label.
    """
    assert LEGEND.metadata.label == "Legend"


def test_legend_uses_legend_html_tag() -> None:
    """
    The Legend component should render as a legend element.
    """
    assert LEGEND.html_tag == "legend"


def test_legend_uses_value_as_content_field() -> None:
    """
    The Legend value should be rendered as element content.
    """
    assert LEGEND.content_field == "value"


def test_legend_defines_expected_fields() -> None:
    """
    The Legend component should define both its global and
    component-specific fields.
    """
    expected_fields = {
        "id",
        "value",
    }

    assert set(LEGEND.fields) == expected_fields


def test_legend_maps_expected_attributes() -> None:
    """
    The Legend component should include the global id attribute.
    """
    expected_attributes = {
        "id": "id",
    }

    assert LEGEND.attribute_fields == expected_attributes


def test_legend_value_is_required() -> None:
    """
    The Legend value should be required.
    """
    assert LEGEND.fields["value"].required is True


def test_legend_value_accepts_string() -> None:
    """
    The Legend value should accept strings.
    """
    LEGEND.fields["value"].validate("Personal Information")


def test_legend_value_rejects_non_string() -> None:
    """
    The Legend value should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        LEGEND.fields["value"].validate(123)


def test_legend_value_rejects_none() -> None:
    """
    The required Legend value should reject None.
    """
    with pytest.raises(FieldValidationError):
        LEGEND.fields["value"].validate(None)