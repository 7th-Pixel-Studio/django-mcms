"""
Tests for the built-in Option component.
"""

import pytest

from mcms.components.components.form import OPTION
from mcms.content.exceptions import FieldValidationError


def test_option_has_expected_identifier() -> None:
    """
    The Option component should expose its stable identifier.
    """
    assert OPTION.metadata.identifier == "option"


def test_option_has_expected_label() -> None:
    """
    The Option component should expose its human-readable label.
    """
    assert OPTION.metadata.label == "Option"


def test_option_uses_option_html_tag() -> None:
    """
    The Option component should render as an option element.
    """
    assert OPTION.html_tag == "option"


def test_option_uses_content_as_content_field() -> None:
    """
    The option content should be rendered as element content.
    """
    assert OPTION.content_field == "content"


def test_option_defines_expected_fields() -> None:
    """
    The Option component should define its expected fields.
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
        "value",
        "selected",
        "disabled",
    }

    assert set(OPTION.fields) == expected_fields


def test_option_maps_expected_attributes() -> None:
    """
    Option fields should map to their corresponding HTML attributes.
    """
    expected_attributes = {
        "id": "id",
        "data-mcms-plugin": "plugin",
        "data-mcms-plugin-options": "plugin_options",
        "value": "value",
        "selected": "selected",
        "disabled": "disabled",
    }

    assert OPTION.attribute_fields == expected_attributes


def test_option_content_is_required() -> None:
    """
    An option should require its displayed label.
    """
    assert OPTION.fields["content"].required is True


def test_option_content_accepts_string() -> None:
    """
    The option content should accept strings.
    """
    OPTION.fields["content"].validate("Kenya")


def test_option_content_rejects_non_string() -> None:
    """
    The option content should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        OPTION.fields["content"].validate(123)


def test_option_content_rejects_none() -> None:
    """
    A missing option content should be rejected.
    """
    with pytest.raises(FieldValidationError):
        OPTION.fields["content"].validate(None)


def test_option_value_is_optional() -> None:
    """
    The value attribute is optional.
    """
    OPTION.fields["value"].validate(None)


def test_option_value_accepts_string() -> None:
    """
    The value attribute should accept strings.
    """
    OPTION.fields["value"].validate("ke")


def test_option_value_rejects_non_string() -> None:
    """
    The value attribute should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        OPTION.fields["value"].validate(123)


def test_option_boolean_attributes_use_boolean_fields() -> None:
    """
    Boolean option attributes should use BooleanField.
    """
    boolean_fields = {
        "selected",
        "disabled",
    }

    for field_name in boolean_fields:
        assert OPTION.fields[field_name].python_type is bool


def test_option_selected_defaults_to_false() -> None:
    """
    An option should not be selected by default.
    """
    assert OPTION.fields["selected"].default is False


def test_option_disabled_defaults_to_false() -> None:
    """
    An option should not be disabled by default.
    """
    assert OPTION.fields["disabled"].default is False
