"""String (mcms.design.serialization.serializers)."""

from mcms.core.exceptions import SerializationError
from mcms.design.serialization.serializers.base import (
    BaseValueSerializer,
)
from mcms.design.styles.values.primitives.string import (
    StringValue,
)


class StringValueSerializer(
    BaseValueSerializer[StringValue],
):
    """
    Serializes and deserializes StringValue instances.
    """

    identifier = "string"

    value_type = StringValue

    def _serialize_value(
        self,
        value: StringValue,
    ) -> str:
        return value.value

    def _deserialize_value(
        self,
        value: object,
    ) -> StringValue:
        if not isinstance(
            value,
            str,
        ):
            raise SerializationError("String value must be a string.")

        return StringValue(
            value,
        )
