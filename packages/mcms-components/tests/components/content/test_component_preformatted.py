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


def test_preformatted_defines_value_field() -> None:
    """
    The Preformatted component should define a required value field.
    """
    assert "value" in PREFORMATTED.fields

    field = PREFORMATTED.fields["value"]

    assert field.name == "value"
    assert field.required is True


def test_preformatted_uses_value_as_content_field() -> None:
    """
    The value field should provide the preformatted content.
    """
    assert PREFORMATTED.content_field == "value"


def test_preformatted_value_accepts_strings() -> None:
    """
    The value field should accept string values.
    """
    PREFORMATTED.fields["value"].validate(
        "line one\nline two",
    )


def test_preformatted_value_rejects_non_strings() -> None:
    """
    The value field should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        PREFORMATTED.fields["value"].validate(123)


def test_preformatted_value_rejects_missing_value() -> None:
    """
    The required value field should reject None.
    """
    with pytest.raises(FieldValidationError):
        PREFORMATTED.fields["value"].validate(None)