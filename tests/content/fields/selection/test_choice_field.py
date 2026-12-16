import pytest

from mcms.content.exceptions import FieldValidationError
from mcms.content.fields.selection.base import Choice
from mcms.content.fields.selection.choice import ChoiceField


def make_field() -> ChoiceField[str]:
    return ChoiceField(
        name="status",
        choices=[
            Choice(
                value="draft",
                label="Draft",
            ),
            Choice(
                value="published",
                label="Published",
            ),
        ],
    )


def test_metadata():
    field = make_field()

    assert field.identifier == "choice"
    assert field.metadata.type_name == "Choice"
    assert field.metadata.widget == "select"

    assert field.metadata.searchable is True
    assert field.metadata.sortable is True
    assert field.metadata.filterable is True


def test_to_python_returns_value():
    field = make_field()

    assert field.to_python("draft") == "draft"


def test_to_python_none():
    field = make_field()

    assert field.to_python(None) is None


def test_validate_valid_choice():
    field = make_field()

    field.validate("draft")


def test_validate_invalid_choice():
    field = make_field()

    with pytest.raises(FieldValidationError):
        field.validate("invalid")


def test_values():
    field = make_field()

    assert field.values == (
        "draft",
        "published",
    )


def test_labels():
    field = make_field()

    assert field.labels == (
        "Draft",
        "Published",
    )
