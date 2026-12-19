"""
Persistence repository for MCMS layouts.

Every layout belongs to a site and its identifier is unique within that site.
Methods that look layouts up by identifier take an optional ``site_id``; when
it is omitted, ``settings.SITE_ID`` is used.
"""

from __future__ import annotations

from uuid import UUID

from mcms.layouts.exceptions import LayoutManagerError
from mcms.layouts.layout import MCMSLayout
from mcms.layouts.mapping import layout_model_to_domain
from mcms.layouts.models.layout import LayoutModel
from mcms.render.serialization import RenderTreeSerializer
from mcms.sites.services import resolve_site_id

_serializer = RenderTreeSerializer()


class LayoutRepository:
    """Store and read layouts."""

    def create(self, layout: MCMSLayout) -> MCMSLayout:
        """Store a new layout; fills in its ``site_id`` and ``id``."""
        layout.site_id = resolve_site_id(layout.site_id)
        model = LayoutModel.objects.create(
            site_id=layout.site_id,
            name=layout.name,
            identifier=layout.identifier,
            render_tree=_serializer.to_json(layout.render_tree),
        )
        layout.id = model.id
        return layout

    def update_by_id(self, id: str | UUID, layout: MCMSLayout) -> MCMSLayout:
        """Overwrite the stored layout with ``id``."""
        LayoutModel.objects.filter(id=id).update(
            name=layout.name,
            identifier=layout.identifier,
            render_tree=_serializer.to_json(layout.render_tree),
        )
        return layout

    def update(self, layout: MCMSLayout) -> MCMSLayout:
        """Overwrite the stored layout with the same id (or identifier and site)."""
        if layout.id is not None:
            matches = LayoutModel.objects.filter(id=layout.id)
        else:
            matches = LayoutModel.objects.filter(
                identifier=layout.identifier, site_id=resolve_site_id(layout.site_id)
            )
        updated = matches.update(
            name=layout.name, render_tree=_serializer.to_json(layout.render_tree)
        )
        if not updated:
            raise LayoutManagerError(
                f"The layout {layout.identifier!r} does not exist, so it cannot be updated."
            )
        return layout

    def get(self, identifier: str, site_id: int | None = None) -> MCMSLayout | None:
        """Return the layout with ``identifier`` on a site, or ``None``."""
        # filter().first() returns None for a missing layout, as the return
        # type promises; objects.get() would raise DoesNotExist instead.
        layout_model = LayoutModel.objects.filter(
            identifier=identifier, site_id=resolve_site_id(site_id)
        ).first()
        if layout_model is None:
            return None
        return layout_model_to_domain(layout_model)

    def get_by_id(self, layout_id: str | UUID) -> MCMSLayout:
        """
        Return the layout with ``layout_id`` (ids are unique across sites).

        Raises
        ------
        LayoutManagerError
            If no layout has this id.
        """
        layout_model = LayoutModel.objects.filter(id=layout_id).first()
        if layout_model is None:
            raise LayoutManagerError(f"No layout exists with the id {layout_id}.")
        return layout_model_to_domain(layout_model)

    def get_all(self, site_id: int | None = None) -> list[MCMSLayout]:
        """Return the layouts of one site, or of every site when ``site_id`` is None."""
        layout_models = LayoutModel.objects.all()
        if site_id is not None:
            layout_models = layout_models.filter(site_id=site_id)
        return [layout_model_to_domain(model) for model in layout_models]

    def delete(self, identifier: str, site_id: int | None = None) -> None:
        """Delete the layout with ``identifier`` on a site."""
        LayoutModel.objects.filter(
            identifier=identifier, site_id=resolve_site_id(site_id)
        ).delete()
