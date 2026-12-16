"""
Tests for the built-in Mark component.
"""

import pytest

from mcms.components.components.content import MARK
from mcms.content.exceptions import FieldValidationError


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


def test_mark_defines_required_content_field() -> None:
    """
    The Mark component should define a required content field.
    """
    assert MARK.fields["content"].required is True


def test_mark_uses_content_as_content_field() -> None:
    """
    The content field should provide the component content.
    """
    assert MARK.content_field == "content"


def test_mark_content_accepts_strings() -> None:
    """
    The content field should accept strings.
    """
    MARK.fields["content"].validate("Important")


def test_mark_content_rejects_non_strings() -> None:
    """
    The content field should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        MARK.fields["content"].validate(123)


def test_mark_content_rejects_missing_value() -> None:
    """
    The required content field should reject None.
    """
    with pytest.raises(FieldValidationError):
        MARK.fields["content"].validate(None)
