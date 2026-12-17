"""Values made of a number and a unit (lengths, durations, angles)."""

from __future__ import annotations

from abc import abstractmethod
from dataclasses import dataclass
from typing import ClassVar

from mcms.design.exceptions import DesignValidationError
from mcms.design.styles.values.literal import LiteralValue
from mcms.design.units.base import Unit


@dataclass(
    frozen=True,
    slots=True,
)
class UnitValue[TUnit: Unit](
    LiteralValue,
):
    """
    Base class for values consisting of
    a numeric value and a unit.
    """

    value: float

    unit: TUnit

    #: The unit enumeration; text units ("rem") are converted to it.
    unit_type: ClassVar[type[Unit]]

    def __post_init__(self) -> None:
        raw: object = self.value
        if isinstance(raw, str):
            # Serialized values arrive as text ("1.5"); store the number.
            object.__setattr__(self, "value", float(raw) if "." in raw else int(raw))
        unit: object = self.unit
        if isinstance(unit, str) and not isinstance(unit, self.unit_type):
            try:
                object.__setattr__(self, "unit", self.unit_type(unit))
            except ValueError as error:
                raise DesignValidationError(f"'{unit}' is not a valid unit.") from error
        # Validate (LiteralValue.__post_init__ is replaced by this one, so it
        # must be called here; before M4c lengths were never validated).
        self._validate()

    @abstractmethod
    def _validate(self) -> None: ...

    def __eq__(self, other: object) -> bool:
        """Equal when the number and the unit are equal."""
        if not isinstance(other, UnitValue):
            return NotImplemented
        return bool(self.value == other.value and self.unit == other.unit)

    def __hash__(self) -> int:
        return hash((self.value, self.unit))
