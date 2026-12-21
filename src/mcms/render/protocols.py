"""Interfaces the render package depends on, so tests can supply stand-ins."""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from mcms.components.component import Component
    from mcms.files.images import ImageDetails


class ComponentLookup(Protocol):
    """What rendering needs from a component registry: lookup by identifier."""

    def get(self, name: str, /) -> Component:
        """Return the component registered as ``name``; raise if there is none."""
        ...


class ImageLookup(Protocol):
    """What rendering needs from the file library: the details of an image's URL."""

    def image_for_url(self, url: str, /) -> ImageDetails | None:
        """Return how to show the library image at ``url``; ``None`` if it is not one."""
        ...
