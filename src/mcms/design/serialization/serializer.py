from typing import Protocol

from mcms.design.styles.values.base import StyleValue


class ValueSerializer(Protocol):
    """
    Defines the interface for serializing and deserializing StyleValue objects.
    """

    identifier: str

    value_type: type[StyleValue]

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
