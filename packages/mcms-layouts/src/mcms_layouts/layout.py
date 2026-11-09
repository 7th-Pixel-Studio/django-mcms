from uuid import UUID

from mcms_render.tree import RenderTree

class MCMSLayout:
    def __init__(self, name: str, identifier: str, render_tree: RenderTree = RenderTree()) -> None:
        self.name = name
        self.identifier = identifier
        self.render_tree = render_tree

    @property
    def content_node(self) -> UUID | None:
        for id, node in self.render_tree.nodes.items():
            if node.component_id == "empty" and node.values["layout-content"]:
                return UUID(id)