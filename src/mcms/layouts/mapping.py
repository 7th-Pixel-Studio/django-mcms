from mcms.layouts.layout import MCMSLayout
from mcms.layouts.models.layout import LayoutModel
from mcms.render.serialization import RenderTreeSerializer


def layout_model_to_domain(layout_model: LayoutModel) -> MCMSLayout:
    render_tree_serializer: RenderTreeSerializer = RenderTreeSerializer()

    return MCMSLayout(
        name=layout_model.name,
        identifier=layout_model.identifier,
        render_tree=render_tree_serializer.from_json(layout_model.render_tree),
        site_id=layout_model.site_id,
        id=layout_model.id,
    )
