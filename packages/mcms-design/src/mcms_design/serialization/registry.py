from mcms_core.registry import Registry
from mcms_core.exceptions import SerializationError, RegistryItemNotFoundError

from mcms_design.serialization.serializer import ValueSerializer
from mcms_design.styles.values.base import StyleValue


class ValueSerializationRegistry(
    Registry[ValueSerializer],
):
    """
    Registry of serializers for StyleValue objects.
    """

    def register(self, item):
        return super().register(item.identifier, item)

    def unregister(self, name):
        return super().unregister(name)

    def serialize(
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
                "Serialized value must contain a "
                "string 'type' field."
            )

        try:
            serializer = self.get(
                identifier,
            )
        except RegistryItemNotFoundError:
            raise SerializationError(
                f"'{identifier}' Token Type not found!"
            )


        return serializer.deserialize(
            data,
        )