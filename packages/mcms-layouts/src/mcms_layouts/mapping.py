from mcms_render.serialization import RenderTreeSerializer

from mcms_layouts.models.layout import LayoutModel
from mcms_layouts.layout import MCMSLayout

def layout_model_to_domain(layout_model: LayoutModel) -> MCMSLayout:
    render_tree_serializer: RenderTreeSerializer = RenderTreeSerializer()
    
    return MCMSLayout(
        name=layout_model.name,
        identifier=layout_model.identifier,
        render_tree=render_tree_serializer.from_json(layout_model.render_tree)
    )