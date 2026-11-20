from typing import ClassVar

import pytest

from mcms_content.exceptions import FieldValidationError
from mcms_content.fields.base import FieldDefinition
from mcms_content.fields.selection.base import (
    BaseSelectionField,
    Choice,
)


class DummySelectionField(BaseSelectionField[str]):
    metadata: ClassVar[FieldDefinition] = FieldDefinition(
        identifier="dummy",
        type_name="Dummy",
        python_type=str,
    )

    def to_python(self, value):
        return value


def test_initialization():
    field = DummySelectionField(
        name="status",
        choices=[
            Choice("draft", "Draft"),
            Choice("published", "Published"),
        ],
    )

    assert field.name == "status"

    assert len(field.choices) == 2


def test_values():
    field = DummySelectionField(
        name="status",
        choices=[
            Choice("draft", "Draft"),
            Choice("published", "Published"),
        ],
    )

    assert field.values == (
        "draft",
        "published",
    )


def test_labels():
    field = DummySelectionField(
        name="status",
        choices=[
            Choice("draft", "Draft"),
            Choice("published", "Published"),
        ],
    )

    assert field.labels == (
        "Draft",
        "Published",
    )


def test_get_label():
    field = DummySelectionField(
        name="status",
        choices=[
            Choice("draft", "Draft"),
            Choice("published", "Published"),
        ],
    )

    assert field.get_label("draft") == "Draft"


def test_get_label_invalid():
    field = DummySelectionField(
        name="status",
        choices=[
            Choice("draft", "Draft"),
        ],
    )

    with pytest.raises(KeyError):
        field.get_label("invalid")


def test_duplicate_choices_raise():
    with pytest.raises(ValueError):
        DummySelectionField(
            name="status",
            choices=[
                Choice("draft", "Draft"),
                Choice("draft", "Again"),
            ],
        )


def test_validate_accepts_choice():
    field = DummySelectionField(
        name="status",
        choices=[
            Choice("draft", "Draft"),
        ],
    )

    field.validate("draft")


def test_validate_rejects_invalid_choice():
    field = DummySelectionField(
        name="status",
        choices=[
            Choice("draft", "Draft"),
        ],
    )

    with pytest.raises(FieldValidationError):
        field.validate("published")
