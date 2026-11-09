from mcms_layouts.models.layout import LayoutModel
from mcms_layouts.mapping import layout_model_to_domain
from mcms_layouts.layout import MCMSLayout

class LayoutRepository:
    def get(
        self,
        identifier: str
    ) -> MCMSLayout:
        layout_model = LayoutModel.objects.get(identifier=identifier)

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
            

    
    