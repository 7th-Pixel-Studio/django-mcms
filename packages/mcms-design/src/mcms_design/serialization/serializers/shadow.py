from mcms_core.exceptions import SerializationError
from mcms_design.serialization.serializers.base import (
    BaseValueSerializer,
)
from mcms_design.styles.values.primitives.shadow import (
    ShadowValue,
)


class ShadowValueSerializer(
    BaseValueSerializer,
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
            raise SerializationError(
                "Shadow value must be a shadow."
            )

        return ShadowValue(
            value,
        )