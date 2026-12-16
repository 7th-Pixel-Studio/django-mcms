import pytest

from mcms.core.exceptions import SerializationError
from mcms.design.serialization.serializers.angle import (
    AngleValueSerializer,
)
from mcms.design.styles.values.primitives.angle import (
    AngleValue,
)
from mcms.design.styles.values.primitives.length import (
    LengthValue,
)


def test_serialize():
    serializer = AngleValueSerializer()

    value = AngleValue("90", "deg")

    assert serializer.serialize(value) == {
        "type": "angle",
        "value": "90deg",
    }


def test_deserialize():
    serializer = AngleValueSerializer()

    value = serializer.deserialize(
        {
            "type": "angle",
            "value": "90deg",
        }
    )

    assert isinstance(
        value,
        AngleValue,
    )

    assert value.value == 90
    assert value.unit == "deg"


def test_serialize_invalid_type_raises():
    serializer = AngleValueSerializer()

    with pytest.raises(TypeError):
        serializer.serialize(
            LengthValue("1rem"),
        )


def test_deserialize_non_string_value_raises():
    serializer = AngleValueSerializer()

    with pytest.raises(SerializationError):
        serializer.deserialize(
            {
                "type": "angle",
                "value": 90,
            }
        )


def test_deserialize_invalid_angle_raises():
    serializer = AngleValueSerializer()

    with pytest.raises(SerializationError):
        serializer.deserialize(
            {
                "type": "angle",
                "value": "banana",
            }
        )
