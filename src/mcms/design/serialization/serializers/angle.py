"""Angle (mcms.design.serialization.serializers)."""

from mcms.core.exceptions import SerializationError
from mcms.design.serialization.serializers.base import (
    BaseValueSerializer,
)
from mcms.design.styles.values.primitives.angle import (
    AngleValue,
)
from mcms.design.units.angle import AngleUnit


class AngleValueSerializer(
    BaseValueSerializer[AngleValue],
):
    """
    Serializes and deserializes AngleValue instances.
    """

    identifier = "angle"

    value_type = AngleValue

    def _serialize_value(self, value: AngleValue) -> str:

        return str(value.value) + value.unit

    def _deserialize_value(
        self,
        value: object,
    ) -> AngleValue:
        if not isinstance(
            value,
            str,
        ):
            raise SerializationError("Angle value must be a string.")

        return AngleValue(*self._number_and_unit(value, AngleUnit))
