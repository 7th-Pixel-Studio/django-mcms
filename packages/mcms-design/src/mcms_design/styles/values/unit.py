from __future__ import annotations

from abc import abstractmethod
from dataclasses import dataclass
from typing import Generic
from typing import TypeVar
from numbers import Real

from mcms_design.styles.values.literal import LiteralValue
from mcms_design.units.base import Unit


TUnit = TypeVar(
    "TUnit",
    bound=Unit,
)


@dataclass(
    frozen=True,
    slots=True,
)
class UnitValue(
    LiteralValue,
    Generic[TUnit],
):
    """
    Base class for values consisting of
    a numeric value and a unit.
    """

    value: Real

    unit: TUnit

    def __post_init__(self):
        if type(self.value) is str:
            object.__setattr__(
                self,
                "value",
                float(self.value) if "." in self.value else int(self.value),
            )

    @abstractmethod
    def _validate(self) -> None: ...

    def __eq__(self, other: UnitValue):
        return self.value == other.value and self.unit == other.unit
