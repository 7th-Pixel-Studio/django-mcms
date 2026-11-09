from mcms_layouts.repository import LayoutRepository
from mcms_layouts.registry import LayoutRegistry
from mcms_layouts.layout import MCMSLayout
from mcms_layouts.exceptions import LayoutManagerError

from mcms_render.tree import RenderTree

class LayoutManager:
    def __init__(self, layout_registry: LayoutRegistry) -> None:
        self.layout_registry = layout_registry
        self.layout_repository = LayoutRepository()

    def load(self) -> None:
        try:
            layouts: list[MCMSLayout] = self.layout_repository.get_all()
            for layout in layouts:
                self.layout_registry.register(layout)
        except:
            raise LayoutManagerError("Layouts already loaded! load() should only be called once!")

    def delete(self, identifier: str) -> None:
        self.layout_repository.delete(identifier)
        if identifier in self.layout_registry:
            self.layout_registry.unregister(identifier)

    def join_layout_to_content(self, layout: MCMSLayout, render_tree: RenderTree) -> RenderTree:
        pass