from mcms_render.serialization import RenderTreeSerializer

from mcms_layouts.models.layout import LayoutModel
from mcms_layouts.mapping import layout_model_to_domain
from mcms_layouts.layout import MCMSLayout

class LayoutRepository:
    def create(
        self,
        layout: MCMSLayout
    ) -> MCMSLayout:
        render_tree_serializer: RenderTreeSerializer = RenderTreeSerializer()

        LayoutModel.objects.create(
            name=layout.name,
            identifier=layout.identifier,
            render_tree=render_tree_serializer.to_json(layout.render_tree)
        )

        return layout

    def update_by_id(
        self,
        id: str,
        layout: MCMSLayout
    ) -> MCMSLayout:
        render_tree_serializer: RenderTreeSerializer = RenderTreeSerializer()

        LayoutModel.objects.filter(
            id=id,
        ).update(
            name=layout.name,
            identifier=layout.identifier,
            render_tree=render_tree_serializer.to_json(layout.render_tree)
        )

        return layout

    def update(
        self,
        layout: MCMSLayout
    ) -> MCMSLayout:
        render_tree_serializer: RenderTreeSerializer = RenderTreeSerializer()

        LayoutModel.objects.filter(
            identifier=layout.identifier,
        ).update(
            name=layout.name,
            render_tree=render_tree_serializer.to_json(layout.render_tree)
        )

        return layout

    def get(
        self,
        identifier: str
    ) -> MCMSLayout | None:
        layout_model = LayoutModel.objects.get(identifier=identifier)

        if not layout_model:
            return None

        return layout_model_to_domain(layout_model)

    def get_by_id(
        self,
        layout_id: str
    ) -> MCMSLayout:
        layout_model = LayoutModel.objects.get(id=layout_id)

        return layout_model_to_domain(layout_model)

    def get_all(
        self,
    ) -> list[MCMSLayout]:
        """ Loads all layouts to the layout_registry. This must be called only once"""
        layout_models = LayoutModel.objects.all()

        result_set = []
        for layout_model in layout_models:
            layout = layout_model_to_domain(layout_model)
            result_set.append(layout)

        return result_set

    def delete(
        self,
        identifier: str
    ):
        LayoutModel.objects.filter(
            identifier=identifier
        ).delete()
            

    
    