"""The interface of token value serializers."""

from typing import Protocol

from mcms.design.styles.values.base import StyleValue


class ValueSerializer(Protocol):
    """
    Defines the interface for serializing and deserializing StyleValue objects.
    """

    @property
    def identifier(self) -> str:
        """The token type this serializer handles (``"length"``)."""
        ...

    def serialize(
        self,
        value: StyleValue,
    ) -> dict[str, object]:
        """
        Serialize a StyleValue into JSON-compatible data.
        """
        ...

    def deserialize(
        self,
        data: dict[str, object],
    ) -> StyleValue:
        """
        Deserialize JSON-compatible data into a StyleValue.
        """
        ...
