"""
Built-in call-to-action templates.

This module defines reusable call-to-action section templates for MCMS.
"""

from mcms_components.apps import MCMSComponentsConfig
from mcms_render import RenderNode, RenderTree

from mcms_templates.definition import TemplateDefinition
from mcms_templates.enums import TemplateKind


def create_cta_centered() -> TemplateDefinition:
    """
    Create the centered call-to-action template definition.

    The template is composed entirely from existing MCMS components.

    The resulting RenderTree has the following structure:

        Column
        ├── Heading
        ├── Text
        └── Button

    Returns:
        A fully initialized centered call-to-action template definition.
    """

    # Resolve the globally available component registry.
    component_registry = MCMSComponentsConfig.component_registry

    # Resolve the component definitions required by the template.
    column_definition = component_registry.get("column")
    heading_definition = component_registry.get("heading")
    text_definition = component_registry.get("paragraph")
    button_definition = component_registry.get("button")

    # Create the root column.
    column = RenderNode(
        component_id=column_definition,
    )

    # Create the CTA heading.
    heading = RenderNode(
        component_id=heading_definition,
        values={
            "level": 2,
            "content": "Ready to Get Started?",
        },
    )

    # Create the supporting text.
    text = RenderNode(
        component_id=text_definition,
        values={
            "content": "Take the next step and get started today.",
        },
    )

    # Create the CTA button.
    button = RenderNode(
        component_id=button_definition,
        values={
            "type": "button",
            "content": "Get Started",
        },
    )

    # Initialize the render tree with the column as its root.
    tree = RenderTree(root=column)

    # Add the CTA content to the root column.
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
        identifier="cta-centered",
        name="CTA — Centered",
        kind=TemplateKind.SECTION,
        description=(
            "A centered call-to-action section containing a heading, "
            "supporting text, and a primary action."
        ),
        tree=tree,
    )