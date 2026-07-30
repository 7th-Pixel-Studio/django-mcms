from mcms_core.exceptions import SerializationError
from mcms_design.serialization.serializers.base import (
    BaseValueSerializer,
)
from mcms_design.styles.values.primitives.length import (
    LengthValue,
)


class LengthValueSerializer(
    BaseValueSerializer,
):
    """
    Serializes and deserializes LengthValue instances.
    """

    identifier = "length"

    value_type = LengthValue

    def _serialize_value(
        self,
        value: LengthValue,
    ) -> str:
        return str(value.value) + value.unit

    def _deserialize_value(
        self,
        value: object,
    ) -> LengthValue:
        if not isinstance(
            value,
            str,
        ):
            raise SerializationError(
                "Length value must be a string."
            )

        return LengthValue(
            *self._split_units(value)
        )