"""Integer (mcms.design.serialization.serializers)."""

from mcms.core.exceptions import SerializationError
from mcms.design.serialization.serializers.base import (
    BaseValueSerializer,
)
from mcms.design.styles.values.primitives.integer import (
    IntegerValue,
)


class IntegerValueSerializer(
    BaseValueSerializer[IntegerValue],
):
    """
    Serializes and deserializes IntegerValue instances.
    """

    identifier = "integer"

    value_type = IntegerValue

    def _serialize_value(
        self,
        value: IntegerValue,
    ) -> int:
        return int(value.value)

    def _deserialize_value(
        self,
        value: object,
    ) -> IntegerValue:
        if isinstance(value, bool) or not isinstance(value, (int, str)):
            raise SerializationError("Integer value must be a whole number.")
        try:
            return IntegerValue(int(value))
        except ValueError as error:
            raise SerializationError(f"{value!r} is not a whole number.") from error
