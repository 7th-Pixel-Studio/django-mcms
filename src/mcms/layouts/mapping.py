"""Turning stored layouts into :class:`~mcms.layouts.layout.MCMSLayout` objects."""

from __future__ import annotations

from mcms.layouts.layout import MCMSLayout
from mcms.layouts.models.layout import LayoutModel
from mcms.render.serialization import RenderTreeSerializer

_serializer = RenderTreeSerializer()


def layout_model_to_domain(layout_model: LayoutModel) -> MCMSLayout:
    """Return the layout stored in ``layout_model``."""
    return MCMSLayout(
        name=layout_model.name,
        identifier=layout_model.identifier,
        render_tree=_serializer.from_json(layout_model.render_tree),
        site_id=layout_model.site_id,
        id=layout_model.id,
    )
