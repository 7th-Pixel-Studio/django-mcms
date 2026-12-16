import pytest

from mcms.content.exceptions import UnsupportedFieldError
from mcms.content.fields.base import Field, FieldDefinition
from mcms.content.registry import FieldRegistry
from mcms.core.exceptions import RegistryItemAlreadyRegisteredError


class DummyField(Field):
    metadata = FieldDefinition(
        identifier="dummy",
        type_name="Dummy",
        python_type=str,
    )


def test_register_field():
    registry = FieldRegistry()

    registry.register(DummyField)

    assert "dummy" in registry.keys()


def test_invalid_class_register():
    registry = FieldRegistry()

    class WeirdClass:
        pass

    with pytest.raises(UnsupportedFieldError):
        registry.register(WeirdClass)


def test_create_field():
    registry = FieldRegistry()

    registry.register(DummyField)

    field = registry.create(
        "dummy",
        name="title",
    )

    assert isinstance(field, DummyField)
    assert field.name == "title"


def test_create_passes_kwargs():
    registry = FieldRegistry()

    registry.register(DummyField)

    field = registry.create(
        "dummy",
        name="title",
        required=True,
        help_text="Some help",
    )

    assert field.required is True
    assert field.help_text == "Some help"


def test_unregister():
    registry = FieldRegistry()

    registry.register(DummyField)

    registry.unregister("dummy")

    assert "dummy" not in registry.keys()


def test_duplicate_registration():
    registry = FieldRegistry()

    registry.register(DummyField)

    with pytest.raises(RegistryItemAlreadyRegisteredError):
        registry.register(DummyField)
