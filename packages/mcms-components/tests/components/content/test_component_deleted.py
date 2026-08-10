"""
Tests for the built-in Deleted component.
"""

import pytest

from mcms_components.components.content import DELETED
from mcms_content.exceptions import FieldValidationError


def test_deleted_has_expected_identifier() -> None:
    """
    The Deleted component should expose its stable identifier.
    """
    assert DELETED.metadata.identifier == "deleted"


def test_deleted_has_expected_label() -> None:
    """
    The Deleted component should expose its human-readable label.
    """
    assert DELETED.metadata.label == "Deleted"


def test_deleted_uses_del_html_tag() -> None:
    """
    The Deleted component should render as a del element.
    """
    assert DELETED.html_tag == "del"


def test_deleted_uses_value_as_content_field() -> None:
    """
    The value field should provide the component content.
    """
    assert DELETED.content_field == "value"


def test_deleted_value_accepts_strings() -> None:
    """
    The value field should accept strings.
    """
    DELETED.fields["value"].validate("2")


def test_deleted_value_rejects_non_strings() -> None:
    """
    The value field should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        DELETED.fields["value"].validate(2)


def test_deleted_value_rejects_missing_value() -> None:
    """
    The required value field should reject None.
    """
    with pytest.raises(FieldValidationError):
        DELETED.fields["value"].validate(None)