"""Breakpoint (mcms.design.styles)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Breakpoint:
    """A named media query, e.g. ``md`` = ``(min-width: 48rem)``."""

    identifier: str
    query: str
