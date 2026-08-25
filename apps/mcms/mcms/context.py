# Global User Variables
# mcms/apps.py
from django.apps import apps
from mcms_render import Renderer, RenderTreeSerializer
from mcms_design import DesignManager

from .models import Destination

class AppContext:

    def __init__(self):
        components_config = apps.get_app_config(
            "mcms_components",
        )
        design_config = apps.get_app_config(
            "mcms_design"
        )
        data_config = apps.get_app_config(
            "mcms_data",
        )

        # Design Manager
        self._design_manager: DesignManager = design_config.manager

        # Register Models
        self._data_registry = data_config.data_registry

        # Render Tree Serializer
        self._render_tree_serializer: RenderTreeSerializer = RenderTreeSerializer()

        # Renderer
        component_registry = components_config.component_registry
        self._renderer: Renderer = Renderer(component_registry, data_config.data_context_executor)

    def register_models(self):
        self._data_registry.register("destinations", Destination)

    @property
    def design_manager(self):
        return self._design_manager

    @property
    def data_registry(self):
        return self._data_registry

    @property
    def render_tree_serializer(self):
        return self._render_tree_serializer

    @property
    def renderer(self):
        return self._renderer