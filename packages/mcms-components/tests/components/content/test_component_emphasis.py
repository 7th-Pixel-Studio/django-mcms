"""
Tests for the built-in Emphasis component.
"""

import pytest

from mcms_components.components.content import EMPHASIS
from mcms_content.exceptions import FieldValidationError


def test_emphasis_has_expected_identifier() -> None:
    """
    The Emphasis component should expose its stable identifier.
    """
    assert EMPHASIS.metadata.identifier == "emphasis"


def test_emphasis_has_expected_label() -> None:
    """
    The Emphasis component should expose its human-readable label.
    """
    assert EMPHASIS.metadata.label == "Emphasis"


def test_emphasis_uses_em_html_tag() -> None:
    """
    The Emphasis component should render as an em element.
    """
    assert EMPHASIS.html_tag == "em"


def test_emphasis_defines_required_value_field() -> None:
    """
    The Emphasis component should define a required value field.
    """
    assert EMPHASIS.fields["value"].required is True


def test_emphasis_uses_value_as_content_field() -> None:
    """
    The value field should provide the component content.
    """
    assert EMPHASIS.content_field == "value"


def test_emphasis_value_accepts_strings() -> None:
    """
    The value field should accept strings.
    """
    EMPHASIS.fields["value"].validate("Important")


def test_emphasis_value_rejects_non_strings() -> None:
    """
    The value field should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        EMPHASIS.fields["value"].validate(123)


def test_emphasis_value_rejects_missing_value() -> None:
    """
    The required value field should reject None.
    """
    with pytest.raises(FieldValidationError):
        EMPHASIS.fields["value"].validate(None)