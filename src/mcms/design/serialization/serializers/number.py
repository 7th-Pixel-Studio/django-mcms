from numbers import Real

from mcms.core.exceptions import SerializationError
from mcms.design.serialization.serializers.base import (
    BaseValueSerializer,
)
from mcms.design.styles.values.primitives.number import (
    NumberValue,
)


class NumberValueSerializer(
    BaseValueSerializer,
):
    """
    Serializes and deserializes NumberValue instances.
    """

    identifier = "number"

    value_type = NumberValue

    def _serialize_value(
        self,
        value: NumberValue,
    ) -> str:
        return value.value

    def _deserialize_value(
        self,
        value: object,
    ) -> NumberValue:
        value = float(value)
        if not isinstance(
            value,
            Real,
        ):
            raise SerializationError("Number value must be a number.")

        return NumberValue(
            value,
        )
