from uuid import UUID

from mcms_layouts.repository import LayoutRepository
from mcms_layouts.registry import LayoutRegistry
from mcms_layouts.layout import MCMSLayout
from mcms_layouts.exceptions import LayoutManagerError

from mcms_render.tree import RenderTree


class LayoutManager:
    def __init__(self, layout_registry: LayoutRegistry) -> None:
        self.layout_registry = layout_registry
        self.layout_repository = LayoutRepository()

    def create_new(
        self, name: str, identifier: str, render_tree: RenderTree = RenderTree()
    ) -> MCMSLayout:
        layout: MCMSLayout = MCMSLayout(
            name=name, identifier=identifier, render_tree=render_tree
        )

        if name not in self.layout_registry:
            self.layout_repository.create(layout)
            self.layout_registry.register_layout(layout)
        else:
            raise LayoutManagerError("Layout Identifier Already Exists!")

        return layout

    def load(self) -> None:
        try:
            layouts: list[MCMSLayout] = self.layout_repository.get_all()
            for layout in layouts:
                self.layout_registry.register_layout(layout)
        except Exception:
            raise LayoutManagerError(
                "Layouts already loaded! load() should only be called once!"
            )

    def update(self, layout: MCMSLayout) -> None:
        self.layout_registry.update(layout.identifier, layout)
        self.layout_repository.update(layout)

    def delete(self, identifier: str) -> None:
        self.layout_repository.delete(identifier)
        if identifier in self.layout_registry:
            self.layout_registry.unregister(identifier)

    def join_layout_to_content(
        self, layout: MCMSLayout, render_tree: RenderTree
    ) -> RenderTree:
        new_render_tree = layout.render_tree.clone(deep_copy=True)
        content_node_id = MCMSLayout.get_content_node(new_render_tree)

        if content_node_id:
            new_render_tree.insert_tree(
                UUID(content_node_id), render_tree, deep_copy=True
            )
        else:
            raise LayoutManagerError(
                "Cannot Join Render Tree to Layout without a Content Node"
            )

        return new_render_tree
