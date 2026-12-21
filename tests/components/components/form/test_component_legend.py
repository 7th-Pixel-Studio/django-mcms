"""
Tests for the built-in Legend component.
"""

import pytest

from mcms.components.components.form import LEGEND
from mcms.content.exceptions import FieldValidationError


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


def test_legend_uses_content_as_content_field() -> None:
    """
    The Legend content should be rendered as element content.
    """
    assert LEGEND.content_field == "content"


def test_legend_defines_expected_fields() -> None:
    """
    The Legend component should define both its global and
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
    }

    assert set(LEGEND.fields) == expected_fields


def test_legend_maps_expected_attributes() -> None:
    """
    The Legend component should include the global id attribute.
    """
    expected_attributes = {
        "id": "id",
        "data-mcms-plugin": "plugin",
        "data-mcms-plugin-options": "plugin_options",
    }

    assert LEGEND.attribute_fields == expected_attributes


def test_legend_content_is_required() -> None:
    """
    The Legend content should be required.
    """
    assert LEGEND.fields["content"].required is True


def test_legend_content_accepts_string() -> None:
    """
    The Legend content should accept strings.
    """
    LEGEND.fields["content"].validate("Personal Information")


def test_legend_content_rejects_non_string() -> None:
    """
    The Legend content should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        LEGEND.fields["content"].validate(123)


def test_legend_content_rejects_none() -> None:
    """
    The required Legend content should reject None.
    """
    with pytest.raises(FieldValidationError):
        LEGEND.fields["content"].validate(None)
