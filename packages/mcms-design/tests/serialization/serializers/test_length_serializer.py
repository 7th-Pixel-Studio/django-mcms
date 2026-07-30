import pytest
from mcms_design.serialization.serializers.length import (
    LengthValueSerializer,
)
from mcms_design.styles.values.primitives.length import (
    LengthValue,
)
from mcms_core.exceptions import SerializationError


def test_serialize():
    serializer = LengthValueSerializer()

    value = LengthValue(
        "1",
        "rem"
    )

    assert serializer.serialize(
        value,
    ) == {
        "type": "length",
        "value": "1rem",
    }


def test_deserialize():
    serializer = LengthValueSerializer()

    value = serializer.deserialize(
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


def test_serialize_invalid_type_raises():
    serializer = LengthValueSerializer()

    with pytest.raises(SerializationError):
        serializer.serialize(
            object(),
        )


def test_deserialize_non_string_value_raises():
    serializer = LengthValueSerializer()

    with pytest.raises(SerializationError):
        serializer.deserialize(
            {
                "type": "length",
                "value": 1,
            },
        )


def test_deserialize_invalid_length_raises():
    serializer = LengthValueSerializer()

    with pytest.raises(SerializationError):
        serializer.deserialize(
            {
                "type": "length",
                "value": "banana",
            },
        )