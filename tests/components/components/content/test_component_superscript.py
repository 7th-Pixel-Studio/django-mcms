"""
Tests for the built-in Superscript component.
"""

import pytest

from mcms.components.components.content import SUPERSCRIPT
from mcms.content.exceptions import FieldValidationError


def test_superscript_has_expected_identifier() -> None:
    assert SUPERSCRIPT.metadata.identifier == "superscript"


def test_superscript_has_expected_label() -> None:
    assert SUPERSCRIPT.metadata.label == "Superscript"


def test_superscript_uses_sup_html_tag() -> None:
    assert SUPERSCRIPT.html_tag == "sup"


def test_superscript_uses_content_as_content_field() -> None:
    assert SUPERSCRIPT.content_field == "content"


def test_superscript_content_accepts_strings() -> None:
    SUPERSCRIPT.fields["content"].validate("2")


def test_superscript_content_rejects_non_strings() -> None:
    with pytest.raises(FieldValidationError):
        SUPERSCRIPT.fields["content"].validate(2)


def test_superscript_content_rejects_missing_value() -> None:
    with pytest.raises(FieldValidationError):
        SUPERSCRIPT.fields["content"].validate(None)
