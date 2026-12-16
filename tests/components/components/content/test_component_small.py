"""
Tests for the built-in Small component.
"""

import pytest

from mcms.components.components.content import SMALL
from mcms.content.exceptions import FieldValidationError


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


def test_small_defines_required_content_field() -> None:
    """
    The Small component should define a required content field.
    """
    assert SMALL.fields["content"].required is True


def test_small_uses_content_as_content_field() -> None:
    """
    The content field should provide the component content.
    """
    assert SMALL.content_field == "content"


def test_small_content_accepts_strings() -> None:
    """
    The content field should accept strings.
    """
    SMALL.fields["content"].validate("Important")


def test_small_content_rejects_non_strings() -> None:
    """
    The content field should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        SMALL.fields["content"].validate(123)


def test_small_content_rejects_missing_value() -> None:
    """
    The required content field should reject None.
    """
    with pytest.raises(FieldValidationError):
        SMALL.fields["content"].validate(None)
