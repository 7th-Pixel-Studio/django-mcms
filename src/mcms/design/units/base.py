"""The base of unit enumerations (lengths, durations, angles)."""

from enum import StrEnum


class Unit(StrEnum):
    """
    Base class for all design units; the value is the CSS unit (``"rem"``).
    """
