from mcms_core.exceptions import SerializationError

from mcms_design.serialization.serializers.base import (
    BaseValueSerializer,
)
from mcms_design.styles.values.primitives.angle import (
    AngleValue,
)


class AngleValueSerializer(
    BaseValueSerializer,
):
    """
    Serializes and deserializes AngleValue instances.
    """

    identifier = "angle"

    value_type = AngleValue

    def _serialize_value(
        self,
        value: AngleValue
    ) -> str:

        return str(value.value) + value.unit

    def _deserialize_value(
        self,
        value: object,
    ) -> AngleValue:
        if not isinstance(
            value,
            str,
        ):
            raise SerializationError(
                "Angle value must be a string."
            )

        return AngleValue(
            *self._split_units(value)
        )