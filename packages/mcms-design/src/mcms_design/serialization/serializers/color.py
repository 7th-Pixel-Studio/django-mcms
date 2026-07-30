from mcms_core.exceptions import SerializationError
from mcms_design.serialization.serializers.base import (
    BaseValueSerializer,
)
from mcms_design.styles.values.primitives.color import (
    ColorValue,
)


class ColorValueSerializer(
    BaseValueSerializer,
):
    """
    Serializes and deserializes ColorValue instances.
    """

    identifier = "color"

    value_type = ColorValue

    def _serialize_value(
        self,
        value: ColorValue,
    ) -> str:
        return value.value

    def _deserialize_value(
        self,
        value: object,
    ) -> ColorValue:
        if not isinstance(
            value,
            str,
        ):
            raise SerializationError(
                "Color value must be a string."
            )

        return ColorValue(
            value,
        )