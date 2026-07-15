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

    @abstractmethod
    def _validate(self) -> None:
        ...