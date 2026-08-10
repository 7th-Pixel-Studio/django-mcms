"""
Tests for the built-in Mark component.
"""

import pytest

from mcms_components.components.content import MARK
from mcms_content.exceptions import FieldValidationError


def test_mark_has_expected_identifier() -> None:
    """
    The Mark component should expose its stable identifier.
    """
    assert MARK.metadata.identifier == "mark"


def test_mark_has_expected_label() -> None:
    """
    The Mark component should expose its human-readable label.
    """
    assert MARK.metadata.label == "Mark"


def test_mark_uses_mark_html_tag() -> None:
    """
    The Mark component should render as an mark elmarkent.
    """
    assert MARK.html_tag == "mark"


def test_mark_defines_required_value_field() -> None:
    """
    The Mark component should define a required value field.
    """
    assert MARK.fields["value"].required is True


def test_mark_uses_value_as_content_field() -> None:
    """
    The value field should provide the component content.
    """
    assert MARK.content_field == "value"


def test_mark_value_accepts_strings() -> None:
    """
    The value field should accept strings.
    """
    MARK.fields["value"].validate("Important")


def test_mark_value_rejects_non_strings() -> None:
    """
    The value field should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        MARK.fields["value"].validate(123)


def test_mark_value_rejects_missing_value() -> None:
    """
    The required value field should reject None.
    """
    with pytest.raises(FieldValidationError):
        MARK.fields["value"].validate(None)