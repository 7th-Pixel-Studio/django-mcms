from enum import Enum


class Unit(str, Enum):
    """
    Base class for all design units.
    """

    def __str__(self) -> str:
        return self.value
