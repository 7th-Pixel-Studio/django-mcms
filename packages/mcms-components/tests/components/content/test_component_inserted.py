"""
Tests for the built-in Inserted component.
"""

import pytest

from mcms_components.components.content import INSERTED
from mcms_content.exceptions import FieldValidationError


def test_inserted_has_expected_identifier() -> None:
    """
    The Inserted component should expose its stable identifier.
    """
    assert INSERTED.metadata.identifier == "inserted"


def test_inserted_has_expected_label() -> None:
    """
    The Inserted component should expose its human-readable label.
    """
    assert INSERTED.metadata.label == "Inserted"


def test_inserted_uses_ins_html_tag() -> None:
    """
    The Inserted component should render as a ins element.
    """
    assert INSERTED.html_tag == "ins"


def test_inserted_uses_value_as_content_field() -> None:
    """
    The value field should provide the component content.
    """
    assert INSERTED.content_field == "value"


def test_inserted_value_accepts_strings() -> None:
    """
    The value field should accept strings.
    """
    INSERTED.fields["value"].validate("2")


def test_inserted_value_rejects_non_strings() -> None:
    """
    The value field should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        INSERTED.fields["value"].validate(2)


def test_inserted_value_rejects_missing_value() -> None:
    """
    The required value field should reject None.
    """
    with pytest.raises(FieldValidationError):
        INSERTED.fields["value"].validate(None)