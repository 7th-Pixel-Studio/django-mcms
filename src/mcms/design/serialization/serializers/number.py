"""Number (mcms.design.serialization.serializers)."""

from mcms.core.exceptions import SerializationError
from mcms.design.serialization.serializers.base import (
    BaseValueSerializer,
)
from mcms.design.styles.values.primitives.number import (
    NumberValue,
)


class NumberValueSerializer(
    BaseValueSerializer[NumberValue],
):
    """
    Serializes and deserializes NumberValue instances.
    """

    identifier = "number"

    value_type = NumberValue

    def _serialize_value(
        self,
        value: NumberValue,
    ) -> float:
        return float(value.value)

    def _deserialize_value(
        self,
        value: object,
    ) -> NumberValue:
        if isinstance(value, bool) or not isinstance(value, (int, float, str)):
            raise SerializationError("Number value must be a number.")
        try:
            return NumberValue(float(value))
        except ValueError as error:
            raise SerializationError(f"{value!r} is not a number.") from error
