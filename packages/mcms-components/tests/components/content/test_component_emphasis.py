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


def test_emphasis_defines_required_content_field() -> None:
    """
    The Emphasis component should define a required content field.
    """
    assert EMPHASIS.fields["content"].required is True


def test_emphasis_uses_content_as_content_field() -> None:
    """
    The content field should provide the component content.
    """
    assert EMPHASIS.content_field == "content"


def test_emphasis_content_accepts_strings() -> None:
    """
    The content field should accept strings.
    """
    EMPHASIS.fields["content"].validate("Important")


def test_emphasis_content_rejects_non_strings() -> None:
    """
    The content field should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        EMPHASIS.fields["content"].validate(123)


def test_emphasis_content_rejects_missing_value() -> None:
    """
    The required content field should reject None.
    """
    with pytest.raises(FieldValidationError):
        EMPHASIS.fields["content"].validate(None)
