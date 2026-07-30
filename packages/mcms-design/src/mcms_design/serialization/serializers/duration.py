from mcms_core.exceptions import SerializationError

from mcms_design.serialization.serializers.base import (
    BaseValueSerializer,
)
from mcms_design.styles.values.primitives.duration import (
    DurationValue,
)


class DurationValueSerializer(
    BaseValueSerializer,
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
            raise SerializationError(
                "Duration value must be a string."
            )

        return DurationValue(
            *self._split_units(value)
        )