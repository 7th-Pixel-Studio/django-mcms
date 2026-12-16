from mcms.core.exceptions import SerializationError
from mcms.design.serialization.serializers.base import (
    BaseValueSerializer,
)
from mcms.design.styles.values.base import StyleValue
from mcms.design.styles.values.primitives.clamp import ClampValue
from mcms.design.styles.values.primitives.length import (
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

    def serialize(self, value: StyleValue) -> dict[str, object]:
        """Serialize a length or a ``clamp()`` length."""
        if isinstance(value, ClampValue):
            return {"type": self.identifier, "value": str(value)}
        return super().serialize(value)

    def _serialize_value(
        self,
        value: LengthValue,
    ) -> str:
        return str(value.value) + value.unit

    def _deserialize_value(
        self,
        value: object,
    ) -> LengthValue | ClampValue:
        if not isinstance(
            value,
            str,
        ):
            raise SerializationError("Length value must be a string.")
        if value.strip().startswith("clamp("):
            return ClampValue(value)

        return LengthValue(*self._split_units(value))
