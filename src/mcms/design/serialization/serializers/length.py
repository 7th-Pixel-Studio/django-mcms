"""Length (mcms.design.serialization.serializers)."""

from mcms.core.exceptions import SerializationError
from mcms.design.serialization.serializers.base import (
    BaseValueSerializer,
)
from mcms.design.styles.values.base import StyleValue
from mcms.design.styles.values.primitives.clamp import ClampValue
from mcms.design.styles.values.primitives.length import (
    LengthValue,
)
from mcms.design.units.length import LengthUnit


class LengthValueSerializer(
    BaseValueSerializer[LengthValue | ClampValue],
):
    """
    Serializes and deserializes LengthValue instances.
    """

    identifier = "length"

    value_type: type[LengthValue | ClampValue] = LengthValue

    def serialize(self, value: StyleValue) -> dict[str, object]:
        """Serialize a length or a ``clamp()`` length."""
        if isinstance(value, ClampValue):
            return {"type": self.identifier, "value": str(value)}
        return super().serialize(value)

    def _serialize_value(
        self,
        value: LengthValue | ClampValue,
    ) -> str:
        return str(value)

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

        return LengthValue(*self._number_and_unit(value, LengthUnit))
