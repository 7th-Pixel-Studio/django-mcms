from numbers import Real

from mcms.core.exceptions import SerializationError
from mcms.design.serialization.serializers.base import (
    BaseValueSerializer,
)
from mcms.design.styles.values.primitives.integer import (
    IntegerValue,
)


class IntegerValueSerializer(
    BaseValueSerializer,
):
    """
    Serializes and deserializes IntegerValue instances.
    """

    identifier = "integer"

    value_type = IntegerValue

    def _serialize_value(
        self,
        value: IntegerValue,
    ) -> str:
        return value.value

    def _deserialize_value(
        self,
        value: object,
    ) -> IntegerValue:
        value = int(value)
        if not isinstance(
            value,
            Real,
        ):
            raise SerializationError("Number value must be a number.")

        return IntegerValue(
            value,
        )
