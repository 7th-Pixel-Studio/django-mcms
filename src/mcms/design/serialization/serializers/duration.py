"""Duration (mcms.design.serialization.serializers)."""

from mcms.core.exceptions import SerializationError
from mcms.design.serialization.serializers.base import (
    BaseValueSerializer,
)
from mcms.design.styles.values.primitives.duration import (
    DurationValue,
)
from mcms.design.units.duration import DurationUnit


class DurationValueSerializer(
    BaseValueSerializer[DurationValue],
):
    """
    Serializes and deserializes DurationValue instances.
    """

    identifier = "duration"

    value_type = DurationValue

    def _serialize_value(
        self,
        value: DurationValue,
    ) -> str:
        return str(value.value) + value.unit

    def _deserialize_value(
        self,
        value: object,
    ) -> DurationValue:
        if not isinstance(
            value,
            str,
        ):
            raise SerializationError("Duration value must be a string.")

        return DurationValue(*self._number_and_unit(value, DurationUnit))
