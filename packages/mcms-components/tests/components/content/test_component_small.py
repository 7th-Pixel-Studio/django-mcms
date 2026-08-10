"""
Tests for the built-in Small component.
"""

import pytest

from mcms_components.components.content import SMALL
from mcms_content.exceptions import FieldValidationError


def test_small_has_expected_identifier() -> None:
    """
    The Small component should expose its stable identifier.
    """
    assert SMALL.metadata.identifier == "small"


def test_small_has_expected_label() -> None:
    """
    The Small component should expose its human-readable label.
    """
    assert SMALL.metadata.label == "Small"


def test_small_uses_small_html_tag() -> None:
    """
    The Small component should render as an small element.
    """
    assert SMALL.html_tag == "small"


def test_small_defines_required_value_field() -> None:
    """
    The Small component should define a required value field.
    """
    assert SMALL.fields["value"].required is True


def test_small_uses_value_as_content_field() -> None:
    """
    The value field should provide the component content.
    """
    assert SMALL.content_field == "value"


def test_small_value_accepts_strings() -> None:
    """
    The value field should accept strings.
    """
    SMALL.fields["value"].validate("Important")


def test_small_value_rejects_non_strings() -> None:
    """
    The value field should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        SMALL.fields["value"].validate(123)


def test_small_value_rejects_missing_value() -> None:
    """
    The required value field should reject None.
    """
    with pytest.raises(FieldValidationError):
        SMALL.fields["value"].validate(None)