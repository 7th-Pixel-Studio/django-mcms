"""
The page content node of a layout.

A layout shows every page of the site inside it; the node marked
``layout-content`` is where the page goes. This template is the way to add
that node in the layout editor.
"""

from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree
from mcms.templates.definition import TemplateDefinition
from mcms.templates.enums import TemplateKind

#: The template's identifier.
LAYOUT_CONTENT_TEMPLATE = "layout-content"


def create_layout_content() -> TemplateDefinition:
    """
    Create the "Layout Data Content" template.

    One ``empty`` node (it renders no element of its own) with
    ``layout-content`` set: the page's content is put inside it.
    """
    tree = RenderTree(root=RenderNode("empty", {"layout-content": True}))
    return TemplateDefinition(
        identifier=LAYOUT_CONTENT_TEMPLATE,
        name="Layout Data Content",
        kind=TemplateKind.LAYOUT,
        description=(
            "Where each page's content goes in a layout. Put it between the "
            "header and the footer; a layout needs one."
        ),
        tree=tree,
    )
