# mcms/runtime.py

from mcms_data.registry import DataRegistry
from mcms_render import Renderer, RenderTreeSerializer
from mcms_design import DesignManager


class MCMSRuntime:
    def __init__(
        self,
        *,
        component_registry,
        data_registry: DataRegistry,
        data_context_executor,
        design_manager: DesignManager
    ) -> None:
        self.component_registry = component_registry
        self.data_registry = data_registry
        self.data_context_executor = data_context_executor

        self.renderer = Renderer(
            component_registry,
            data_context_executor,
        )

        self.serializer = RenderTreeSerializer()
        self.design_manager = design_manager