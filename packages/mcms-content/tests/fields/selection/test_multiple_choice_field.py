import pytest

from mcms_content.exceptions import FieldValidationError
from mcms_content.fields.selection.base import Choice
from mcms_content.fields.selection.multiple_choice import (
    MultipleChoiceField,
)


def make_field():
    return MultipleChoiceField(
        name="categories",
        choices=[
            Choice("news", "News"),
            Choice("events", "Events"),
            Choice("blog", "Blog"),
        ],
    )


def test_metadata():
    field = make_field()

    assert field.identifier == "multiple_choice"
    assert field.metadata.multiple is True
    assert field.metadata.widget == "checkbox-group"


def test_to_python_list():
    field = make_field()

    assert field.to_python(
        ["news", "blog"]
    ) == ["news", "blog"]


def test_to_python_tuple():
    field = make_field()

    assert field.to_python(
        ("news", "blog")
    ) == ["news", "blog"]


def test_to_python_set():
    field = make_field()

    result = field.to_python(
        {"news", "blog"}
    )

    assert set(result) == {
        "news",
        "blog",
    }


def test_to_python_none():
    field = make_field()

    assert field.to_python(None) == []


def test_invalid_input():
    field = make_field()

    with pytest.raises(FieldValidationError):
        field.to_python("news")


def test_validate_valid_values():
    field = make_field()

    field.validate(
        ["news"]
    )


def test_validate_empty_list():
    field = make_field()

    field.validate([])


def test_validate_invalid_choice():
    field = make_field()

    with pytest.raises(FieldValidationError):
        field.validate(
            ["invalid"]
        )