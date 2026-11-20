"""
Tests for the built-in Label component.
"""

import pytest

from mcms_components.components.form import LABEL
from mcms_content.exceptions import FieldValidationError


def test_label_has_expected_identifier() -> None:
    """
    The Label component should expose its stable identifier.
    """
    assert LABEL.metadata.identifier == "label"


def test_label_has_expected_label() -> None:
    """
    The Label component should expose its human-readable label.
    """
    assert LABEL.metadata.label == "Label"


def test_label_uses_label_html_tag() -> None:
    """
    The Label component should render as a label element.
    """
    assert LABEL.html_tag == "label"


def test_label_defines_content_field() -> None:
    """
    The Label component should define a content field.
    """
    assert "content" in LABEL.fields


def test_label_content_is_required() -> None:
    """
    The Label content should be required.
    """
    assert LABEL.fields["content"].required is True


def test_label_defines_for_field() -> None:
    """
    The Label component should define a field for its associated
    form control identifier.
    """
    assert "for" in LABEL.fields


def test_label_for_field_is_optional() -> None:
    """
    The Label ``for`` field should be optional because a label may
    associate with a control through nesting.
    """
    assert LABEL.fields["for"].required is False


def test_label_uses_content_as_content_field() -> None:
    """
    The content field should provide the label's textual content.
    """
    assert LABEL.content_field == "content"


def test_label_maps_for_field_to_html_attribute() -> None:
    """
    The ``for`` field should be rendered as the HTML ``for`` attribute.
    """
    assert LABEL.attribute_fields["for"] == "for"


def test_label_content_accepts_strings() -> None:
    """
    The content field should accept strings.
    """
    LABEL.fields["content"].validate("Email address")


def test_label_content_rejects_non_strings() -> None:
    """
    The content field should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        LABEL.fields["content"].validate(123)


def test_label_content_rejects_missing_value() -> None:
    """
    The required content field should reject None.
    """
    with pytest.raises(FieldValidationError):
        LABEL.fields["content"].validate(None)


def test_label_for_accepts_strings() -> None:
    """
    The ``for`` field should accept strings.
    """
    LABEL.fields["for"].validate("email")


def test_label_for_allows_none() -> None:
    """
    The optional ``for`` field should allow None.
    """
    LABEL.fields["for"].validate(None)
