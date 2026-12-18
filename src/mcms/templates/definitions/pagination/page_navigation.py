"""
Built-in page navigation templates.

This module defines reusable page navigation templates for MCMS.
"""

from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree
from mcms.templates.definition import TemplateDefinition
from mcms.templates.enums import TemplateKind


def create_page_navigation() -> TemplateDefinition:
    """
    Create the page navigation template definition.

    The template is composed entirely from existing MCMS navigation
    components.

    The resulting RenderTree has the following structure:

        Row
        ├── Navigation Button (Previous)
        ├── Current Page
        └── Navigation Button (Next)

    Returns:
        A fully initialized page navigation template definition.
    """

    # Create the root row.
    row = RenderNode(
        component_id="row",
    )

    # Create the previous-page navigation button.
    previous_button = RenderNode(
        component_id="navigation_button",
        values={
            "data-direction": "previous",
            "content": "Previous",
            # The pagination key of the data context to page through, and
            # its number of pages (bind it: --posts.pagination.pages--).
            "data-key": "posts",
            "data-total": 1,
            "disabled": False,
        },
    )

    # Create the current-page indicator.
    current_page = RenderNode(
        component_id="current_page",
    )

    # Create the next-page navigation button.
    next_button = RenderNode(
        component_id="navigation_button",
        values={
            "data-direction": "next",
            "content": "Next",
            # The pagination key of the data context to page through, and
            # its number of pages (bind it: --posts.pagination.pages--).
            "data-key": "posts",
            "data-total": 1,
            "disabled": False,
        },
    )

    # Initialize the render tree with the row as its root.
    tree = RenderTree(root=row)

    # Add the navigation components to the root row.
    tree.add_child(
        parent_id=row.id,
        child=previous_button,
    )

    tree.add_child(
        parent_id=row.id,
        child=current_page,
    )

    tree.add_child(
        parent_id=row.id,
        child=next_button,
    )

    return TemplateDefinition(
        identifier="page-navigation",
        name="Page Navigation",
        kind=TemplateKind.SECTION,
        description=(
            "A page navigation section with previous, current page, "
            "and next page controls."
        ),
        tree=tree,
    )
