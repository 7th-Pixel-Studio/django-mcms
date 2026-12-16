"""
Tests for the built-in Inserted component.
"""

import pytest

from mcms.components.components.content import INSERTED
from mcms.content.exceptions import FieldValidationError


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


def test_inserted_uses_content_as_content_field() -> None:
    """
    The content field should provide the component content.
    """
    assert INSERTED.content_field == "content"


def test_inserted_content_accepts_strings() -> None:
    """
    The content field should accept strings.
    """
    INSERTED.fields["content"].validate("2")


def test_inserted_content_rejects_non_strings() -> None:
    """
    The content field should reject non-string values.
    """
    with pytest.raises(FieldValidationError):
        INSERTED.fields["content"].validate(2)


def test_inserted_content_rejects_missing_value() -> None:
    """
    The required content field should reject None.
    """
    with pytest.raises(FieldValidationError):
        INSERTED.fields["content"].validate(None)
