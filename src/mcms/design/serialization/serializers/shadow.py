"""Shadow (mcms.design.serialization.serializers)."""

from mcms.core.exceptions import SerializationError
from mcms.design.serialization.serializers.base import (
    BaseValueSerializer,
)
from mcms.design.styles.values.primitives.shadow import (
    ShadowValue,
)


class ShadowValueSerializer(
    BaseValueSerializer[ShadowValue],
):
    """
    Serializes and deserializes ShadowValue instances.
    """

    identifier = "shadow"

    value_type = ShadowValue

    def _serialize_value(
        self,
        value: ShadowValue,
    ) -> str:
        return value.value

    def _deserialize_value(
        self,
        value: object,
    ) -> ShadowValue:
        if not isinstance(
            value,
            str,
        ):
            raise SerializationError("Shadow value must be a shadow.")

        return ShadowValue(
            value,
        )
