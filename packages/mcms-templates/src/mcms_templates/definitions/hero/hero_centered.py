"""
Built-in hero templates.

This module contains factory functions used to construct the built-in
hero template definitions.
"""

from mcms_components.apps import MCMSComponentsConfig
from mcms_render import RenderNode, RenderTree

from mcms_templates.definition import TemplateDefinition
from mcms_templates.enums import TemplateKind


def create_hero_centered() -> TemplateDefinition:
    """
    Create the centered hero template definition.

    The template is composed entirely from existing MCMS components
    resolved through the global component registry.

    The resulting template contains the following structure:

        Column
        ├── Heading
        ├── Text
        ├── Row
        │   ├── Button
        │   └── Button
        └── Image

    Returns:
        A fully initialized centered hero TemplateDefinition.

    Raises:
        KeyError:
            If one of the required components has not been registered.
    """

    # The component registry is initialized by MCMSComponentsConfig
    # before mcms_templates is initialized.
    component_registry = MCMSComponentsConfig.component_registry

    # Resolve the component definitions required by this template.
    column_definition = component_registry.get("column")
    heading_definition = component_registry.get("heading")
    paragraph_definition = component_registry.get("paragraph")
    row_definition = component_registry.get("row")
    button_definition = component_registry.get("button")
    image_definition = component_registry.get("image")

    # Create the root node of the template.
    column = RenderNode(
        component_id=column_definition,
    )

    # Create the heading.
    heading = RenderNode(
        component_id=heading_definition,
        values={
            "level": 1,
            "content": "My Heading"
        }
    )

    # Create the supporting text.
    text = RenderNode(
        component_id=paragraph_definition,
        values={
            "content": "Supporting Text"
        }
    )

    # Create the action container.
    actions = RenderNode(
        component_id=row_definition,
    )

    # Create the primary and secondary actions.
    primary_button = RenderNode(
        component_id=button_definition,
        values={
            "type": "button",
            "content": "Read More"
        }
    )

    secondary_button = RenderNode(
        component_id=button_definition,
        values={
            "type": "button",
            "content": "Call to Action"
        }
    )

    # Create the hero image.
    image = RenderNode(
        component_id=image_definition,
        values={
            "src": "#",
            "alt": "Hero Image"
        }
    )

    # The root node establishes the initial RenderTree.
    tree = RenderTree(root=column)

    # Add the direct children of the hero's root column.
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
        child=actions,
    )

    # Add the two buttons to the action row.
    tree.add_child(
        parent_id=actions.id,
        child=primary_button,
    )

    tree.add_child(
        parent_id=actions.id,
        child=secondary_button,
    )

    # Add the image to the hero.
    tree.add_child(
        parent_id=column.id,
        child=image,
    )

    return TemplateDefinition(
        identifier="hero-centered",
        name="Hero — Centered",
        kind=TemplateKind.SECTION,
        description=(
            "A centered hero section containing a heading, supporting "
            "text, primary and secondary actions, and an image."
        ),
        tree=tree,
    )