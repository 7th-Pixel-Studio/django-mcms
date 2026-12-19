from dataclasses import FrozenInstanceError

import pytest

from mcms.content.exceptions import FieldValidationError
from mcms.content.fields.base import (
    Field,
    FieldDefinition,
)


class DummyField(Field):
    metadata = FieldDefinition(
        identifier="dummy",
        type_name="Dummy",
        python_type=str,
    )


def test_initialization():
    field = DummyField(
        name="title",
        required=True,
        default="Hello",
        unique=True,
        help_text="Some help",
    )

    assert field.name == "title"
    assert field.label == "Title"
    assert field.required is True
    assert field.default == "Hello"
    assert field.unique is True
    assert field.help_text == "Some help"


def test_field_definition_defaults():
    definition = FieldDefinition(
        identifier="text",
        type_name="Text",
        python_type=str,
    )

    assert definition.searchable is False
    assert definition.sortable is False
    assert definition.filterable is False
    assert definition.repeatable is False


def test_custom_label():
    field = DummyField(
        name="title",
        label="Page Title",
    )

    assert field.label == "Page Title"


def test_identifier():
    field = DummyField(name="title")

    assert field.identifier == "dummy"


def test_python_type():
    field = DummyField(name="title")

    assert field.python_type is str


def test_required_validation():
    field = DummyField(
        name="title",
        required=True,
    )

    with pytest.raises(FieldValidationError):
        field.validate(None)


def test_optional_validation():
    field = DummyField(
        name="title",
        required=False,
    )

    field.validate(None)


def test_to_python_returns_value():
    field = DummyField(name="title")

    value = object()

    assert field.to_python(value) is value


def test_serialize_returns_value():
    field = DummyField(name="title")

    value = object()

    assert field.serialize(value) is value


def test_deserialize_calls_to_python():
    field = DummyField(name="title")

    value = object()

    assert field.deserialize(value) is value


def test_field_definition_is_immutable():
    definition = FieldDefinition(
        identifier="text",
        type_name="Text",
        python_type=str,
    )

    with pytest.raises(FrozenInstanceError):
        definition.identifier = "other"
