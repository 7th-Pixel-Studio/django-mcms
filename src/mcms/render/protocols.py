"""Interfaces the render package depends on, so tests can supply stand-ins."""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from mcms.components.component import Component


class ComponentLookup(Protocol):
    """What rendering needs from a component registry: lookup by identifier."""

    def get(self, name: str, /) -> Component:
        """Return the component registered as ``name``; raise if there is none."""
        ...
