"""Enumerations used by built-in components."""

from enum import StrEnum


class NavigationDirection(StrEnum):
    """Direction of a navigation button: to the previous or next page."""

    PREVIOUS = "previous"
    NEXT = "next"
