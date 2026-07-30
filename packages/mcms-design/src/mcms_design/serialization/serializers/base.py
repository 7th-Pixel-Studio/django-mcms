import re

from typing import Any

from mcms_core.exceptions import SerializationError
from mcms_design.styles.values.base import StyleValue


class BaseValueSerializer:
    """
    Base implementation for serializers of simple StyleValue types.
    """

    identifier: str

    value_type: type[StyleValue]


    def serialize(
        self,
        value: StyleValue,
    ) -> dict[str, object]:
        if not isinstance(
            value,
            self.value_type,
        ):
            raise SerializationError(
                f"Expected {self.value_type.__name__}, "
                f"got {type(value).__name__}."
            )

        return {
            "type": self.identifier,
            "value": self._serialize_value(
                value,
            ),
        }

    def deserialize(
        self,
        data: dict[str, object],
    ) -> StyleValue:
        value = data.get(
            "value",
        )

        return self._deserialize_value(
            value,
        )

    def _serialize_value(
        self,
        value: StyleValue,
    ) -> Any:
        raise NotImplementedError

    def _deserialize_value(
        self,
        value: object,
    ) -> StyleValue:
        raise NotImplementedError
    
    def _split_units(self, value: str) -> tuple:
        """
            Separates the real value of the unit from it's unit enum,
            then returns a tuple.

            Args:
                value: String value containing the unit with it's number value and unit representation

            Returns:
                Tuple of number value and unit value

            Raises:
                SerializationError if value and unit not found
        """

        match = re.findall(r"^(\d*\.?\d+)(.*)", value)
        if match:
            return match[0]

        raise SerializationError(
            "UnitValue must have both number value and unit value"
        )