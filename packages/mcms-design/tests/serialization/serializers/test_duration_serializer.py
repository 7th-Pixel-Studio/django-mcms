import pytest

from mcms_core.exceptions import SerializationError
from mcms_design.serialization.serializers.duration import (
    DurationValueSerializer,
)
from mcms_design.styles.values.primitives.duration import (
    DurationValue,
)
from mcms_design.styles.values.primitives.length import (
    LengthValue,
)


def test_serialize():
    serializer = DurationValueSerializer()

    value = DurationValue("250", "ms")

    assert serializer.serialize(value) == {
        "type": "duration",
        "value": "250ms",
    }


def test_deserialize():
    serializer = DurationValueSerializer()

    value = serializer.deserialize(
        {
            "type": "duration",
            "value": "250ms",
        }
    )

    assert isinstance(
        value,
        DurationValue,
    )

    assert value.value == 250
    assert value.unit == "ms"


def test_serialize_invalid_type_raises():
    serializer = DurationValueSerializer()

    with pytest.raises(SerializationError):
        serializer.serialize(
            LengthValue("1", "rem"),
        )


def test_deserialize_non_string_value_raises():
    serializer = DurationValueSerializer()

    with pytest.raises(SerializationError):
        serializer.deserialize(
            {
                "type": "duration",
                "value": 250,
            }
        )


def test_deserialize_invalid_duration_raises():
    serializer = DurationValueSerializer()

    with pytest.raises(SerializationError):
        serializer.deserialize(
            {
                "type": "duration",
                "value": "banana",
            }
        )
