"""Registries used by :mod:`mcms.design.serialization`."""

from mcms.core.exceptions import RegistryItemNotFoundError, SerializationError
from mcms.core.registry import Registry
from mcms.design.serialization.serializer import ValueSerializer
from mcms.design.styles.values.base import StyleValue


class ValueSerializationRegistry(
    Registry[ValueSerializer],
):
    """
    Registry of serializers for StyleValue objects.
    """

    def register(  # type: ignore[override]
        self, item: ValueSerializer
    ) -> None:
        """Register ``item`` under its own ``identifier``."""
        super().register(item.identifier, item)

    def serialize(  # type: ignore[override]
        self,
        value: StyleValue,
    ) -> dict[str, object]:
        """
        Serialize a StyleValue.
        """

        serializer = self.get(
            value.type,
        )

        return serializer.serialize(
            value,
        )

    def deserialize(
        self,
        data: dict[str, object],
    ) -> StyleValue:
        """
        Deserialize a serialized StyleValue.
        """

        identifier = data.get(
            "type",
        )

        if not isinstance(
            identifier,
            str,
        ):
            raise SerializationError(
                "Serialized value must contain a string 'type' field."
            )

        try:
            serializer = self.get(
                identifier,
            )
        except RegistryItemNotFoundError:
            raise SerializationError(f"Unknown token type '{identifier}'.") from None

        return serializer.deserialize(
            data,
        )
