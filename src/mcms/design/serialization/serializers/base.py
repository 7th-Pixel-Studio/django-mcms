"""Base class for serializers of one StyleValue type (``{"type", "value"}``)."""

from __future__ import annotations

import re

from mcms.core.exceptions import SerializationError
from mcms.design.styles.values.base import StyleValue
from mcms.design.units.base import Unit


class BaseValueSerializer[V: StyleValue]:
    """
    Base implementation for serializers of simple StyleValue types.
    """

    identifier: str

    value_type: type[V]

    def serialize(
        self,
        value: StyleValue,
    ) -> dict[str, object]:
        """Return a JSON-compatible representation."""
        if not isinstance(
            value,
            self.value_type,
        ):
            raise SerializationError(
                f"Expected {self.value_type.__name__}, got {type(value).__name__}."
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
        """Rebuild a value from its JSON-compatible representation."""
        value = data.get(
            "value",
        )

        return self._deserialize_value(
            value,
        )

    def _serialize_value(
        self,
        value: V,
    ) -> object:
        raise NotImplementedError

    def _deserialize_value(
        self,
        value: object,
    ) -> V:
        raise NotImplementedError

    def _number_and_unit[U: Unit](
        self, value: str, unit_type: type[U]
    ) -> tuple[int | float, U]:
        """
        Return the number and the unit of ``"1.5rem"``-style text.

        Raises
        ------
        SerializationError
            If the text is not a number followed by a unit of ``unit_type``.
        """
        number, unit = self._split_units(value.strip())
        if unit == "" and float(number) == 0:
            # CSS allows a bare zero ("margin: 0"), and the theme checker
            # accepts it, so the importer does too. It is stored with the
            # unit type's first unit (px, ms, deg).
            return 0, next(iter(unit_type))
        try:
            return (float(number) if "." in number else int(number)), unit_type(unit)
        except ValueError as error:
            raise SerializationError(
                f"'{value}' does not have a valid unit."
            ) from error

    def _split_units(self, value: str) -> tuple[str, str]:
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

        match = re.findall(r"^(-?\d*\.?\d+)(.*)", value)
        if match:
            number, unit = match[0]
            return str(number), str(unit)

        raise SerializationError("UnitValue must have both number value and unit value")
