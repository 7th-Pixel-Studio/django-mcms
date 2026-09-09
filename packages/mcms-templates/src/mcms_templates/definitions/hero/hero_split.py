"""
Built-in hero templates.

This module defines reusable hero section templates for MCMS.
"""

from mcms_components.apps import MCMSComponentsConfig
from mcms_render import RenderNode, RenderTree

from mcms_templates.definition import TemplateDefinition
from mcms_templates.enums import TemplateKind

def create_hero_split() -> TemplateDefinition:
    """
    Create the split hero template definition.

    The template is composed entirely from existing MCMS components.

    The resulting RenderTree has the following structure:

        Row
        ├── Column
        │   ├── Heading
        │   ├── Text
        │   └── Button
        └── Image

    Returns:
        A fully initialized split hero template definition.
    """

    # Resolve the globally available component registry.
    component_registry = MCMSComponentsConfig.component_registry

    # Resolve the component definitions required by the template.
    row_definition = component_registry.get("row")
    column_definition = component_registry.get("column")
    heading_definition = component_registry.get("heading")
    paragraph_definition = component_registry.get("paragraph")
    button_definition = component_registry.get("button")
    image_definition = component_registry.get("image")

    # Create the root row.
    row = RenderNode(
        component_id=row_definition,
    )

    # Create the content column.
    column = RenderNode(
        component_id=column_definition,
    )

    # Create the heading.
    heading = RenderNode(
        component_id=heading_definition,
        values={
            "level": 1,
            "content": "My Heading",
        },
    )

    # Create the supporting text.
    text = RenderNode(
        component_id=paragraph_definition,
        values={
            "content": "Supporting Text",
        },
    )

    # Create the call-to-action button.
    button = RenderNode(
        component_id=button_definition,
        values={
            "type": "button",
            "content": "Get Started",
        },
    )

    # Create the hero image.
    image = RenderNode(
        component_id=image_definition,
        values={
            "src": "#",
            "alt": "Hero Image",
        },
    )

    # Initialize the render tree with the row as its root.
    tree = RenderTree(root=row)

    # Add the content column and image to the root row.
    tree.add_child(
        parent_id=row.id,
        child=column,
    )

    tree.add_child(
        parent_id=row.id,
        child=image,
    )

    # Add the content components to the column.
    tree.add_child(
        parent_id=column.id,
        child=heading,
    )

    tree.add_child(
        parent_id=column.id,
        child=text,
    )

    tree.add_child(
        parent_id=column.id,
        child=button,
    )

    return TemplateDefinition(
        identifier="hero-split",
        name="Hero — Split",
        kind=TemplateKind.SECTION,
        description=(
            "A split hero section with textual content and a call to "
            "action alongside an image."
        ),
        tree=tree,
    )