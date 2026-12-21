"""Where the renderer finds a site's shared sections."""

from __future__ import annotations

from mcms.render.tree import RenderTree


class SiteSections:
    """
    The published sections of one site, for the renderer and search
    (:class:`~mcms.render.protocols.SectionLookup`).

    Each section is read once per instance; create one per render.
    """

    def __init__(self, site_id: int) -> None:
        """The sections of ``site_id``."""
        self.site_id = site_id
        self._trees: dict[str, RenderTree | None] = {}

    def section_tree(self, identifier: str, /) -> RenderTree | None:
        """Return the published tree of ``identifier``; ``None`` if there is none."""
        if identifier not in self._trees:
            from mcms.sections.repository import SectionRepository

            self._trees[identifier] = SectionRepository().published_tree(
                self.site_id, identifier
            )
        return self._trees[identifier]
