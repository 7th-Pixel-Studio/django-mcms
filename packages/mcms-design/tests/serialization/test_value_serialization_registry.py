import pytest

from mcms_core.exceptions import RegistryItemNotFoundError, SerializationError

from mcms_design.serialization.registry import (
    ValueSerializationRegistry,
)
from mcms_design.serialization.serializers.length import (
    LengthValueSerializer,
)
from mcms_design.serialization.serializers.color import (
    ColorValueSerializer,
)
from mcms_design.styles.values.primitives.length import (
    LengthValue,
)
from mcms_design.styles.values.primitives.color import (
    ColorValue,
)

def test_register_serializer():
    registry = ValueSerializationRegistry()

    serializer = LengthValueSerializer()

    registry.register(serializer)

    assert registry.get("length") is serializer

def test_register_multiple_serializers():
    registry = ValueSerializationRegistry()

    registry.register(
        LengthValueSerializer(),
    )

    registry.register(
        ColorValueSerializer(),
    )

    assert isinstance(
        registry.get("length"),
        LengthValueSerializer,
    )

    assert isinstance(
        registry.get("color"),
        ColorValueSerializer,
    )

def test_get_unknown_serializer_raises():
    registry = ValueSerializationRegistry()

    with pytest.raises(
        RegistryItemNotFoundError,
    ):
        registry.get("unknown")

def test_serialize():
    registry = ValueSerializationRegistry()

    registry.register(
        LengthValueSerializer(),
    )

    result = registry.serialize(
        LengthValue("1", "rem"),
    )

    assert result == {
        "type": "length",
        "value": "1rem",
    }

def test_deserialize():
    registry = ValueSerializationRegistry()

    registry.register(
        LengthValueSerializer(),
    )

    value = registry.deserialize(
        {
            "type": "length",
            "value": "1rem",
        },
    )

    assert isinstance(
        value,
        LengthValue,
    )

    assert value.value == 1
    assert value.unit == "rem"

def test_deserialize_unknown_type_raises():
    registry = ValueSerializationRegistry()

    with pytest.raises(
        SerializationError,
    ):
        registry.deserialize(
            {
                "type": "banana",
                "value": "abc",
            },
        )

def test_deserialize_missing_type_raises():
    registry = ValueSerializationRegistry()

    with pytest.raises(
        SerializationError,
    ):
        registry.deserialize(
            {
                "value": "1rem",
            },
        )

def test_serialize_unregistered_value_type_raises():
    registry = ValueSerializationRegistry()

    with pytest.raises(
        RegistryItemNotFoundError,
    ):
        registry.serialize(
            LengthValue("1", "rem"),
        )