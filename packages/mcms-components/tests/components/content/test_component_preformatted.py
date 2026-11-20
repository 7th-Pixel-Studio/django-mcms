"""
Tests for the built-in Preformatted component.
"""

import pytest

from mcms_components.components.content import PREFORMATTED
from mcms_content.exceptions import FieldValidationError


def test_preformatted_has_expected_identifier() -> None:
    """
    The Preformatted component should expose its stable identifier.
    """
    assert PREFORMATTED.metadata.identifier == "preformatted"


def test_preformatted_has_expected_label() -> None:
    """
    The Preformatted component should expose its human-readable label.
    """
    assert PREFORMATTED.metadata.label == "Preformatted"


def test_preformatted_uses_pre_html_tag() -> None:
    """
    The Preformatted component should render as a pre element.
    """
    assert PREFORMATTED.html_tag == "pre"


def test_preformatted_defines_content_field() -> None:
    """
    The Preformatted component should define a required content field.
    """
    assert "content" in PREFORMATTED.fields

    field = PREFORMATTED.fields["content"]

    assert field.name == "content"
    assert field.required is True


def test_preformatted_uses_content_as_content_field() -> None:
    """
    The content field should provide the preformatted content.
    """
    assert PREFORMATTED.content_field == "content"


def test_preformatted_content_accepts_strings() -> None:
    """
    The content field should accept string values.
    """
    PREFORMATTED.fields["content"].validate(
        "line one\nline two",
    )


def test_preformatted_content_rejects_non_strings() -> None:
    """
    The content field should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        PREFORMATTED.fields["content"].validate(123)


def test_preformatted_content_rejects_missing_value() -> None:
    """
    The required content field should reject None.
    """
    with pytest.raises(FieldValidationError):
        PREFORMATTED.fields["content"].validate(None)
