"""
Built-in content templates.

This module defines reusable content section templates for MCMS.
"""

from mcms_components.apps import MCMSComponentsConfig
from mcms_render import RenderNode, RenderTree

from mcms_templates.definition import TemplateDefinition
from mcms_templates.enums import TemplateKind


def create_content_two_column() -> TemplateDefinition:
    """
    Create the two-column content template definition.

    The template is composed entirely from existing MCMS components.

    The resulting RenderTree has the following structure:

        Row
        ├── Column
        │   ├── Heading
        │   ├── Text
        │   └── Button
        └── Column
            ├── Heading
            └── Text

    Returns:
        A fully initialized two-column content template definition.
    """

    # Resolve the globally available component registry.
    component_registry = MCMSComponentsConfig.component_registry

    # Resolve the component definitions required by the template.
    row_definition = component_registry.get("row")
    column_definition = component_registry.get("column")
    heading_definition = component_registry.get("heading")
    text_definition = component_registry.get("paragraph")
    button_definition = component_registry.get("button")

    # Create the root row.
    row = RenderNode(
        component_id=row_definition,
    )

    # Create the left content column.
    primary_column = RenderNode(
        component_id=column_definition,
    )

    # Create the right content column.
    secondary_column = RenderNode(
        component_id=column_definition,
    )

    # Create the primary heading.
    primary_heading = RenderNode(
        component_id=heading_definition,
        values={
            "level": 2,
            "content": "Primary Heading",
        },
    )

    # Create the primary supporting text.
    primary_text = RenderNode(
        component_id=text_definition,
        values={
            "content": "Primary content goes here.",
        },
    )

    # Create the primary action.
    primary_button = RenderNode(
        component_id=button_definition,
        values={
            "type": "button",
            "content": "Learn More",
        },
    )

    # Create the secondary heading.
    secondary_heading = RenderNode(
        component_id=heading_definition,
        values={
            "level": 2,
            "content": "Secondary Heading",
        },
    )

    # Create the secondary supporting text.
    secondary_text = RenderNode(
        component_id=text_definition,
        values={
            "content": "Secondary content goes here.",
        },
    )

    # Initialize the render tree with the row as its root.
    tree = RenderTree(root=row)

    # Add both content columns to the root row.
    tree.add_child(
        parent_id=row.id,
        child=primary_column,
    )

    tree.add_child(
        parent_id=row.id,
        child=secondary_column,
    )

    # Add the primary column's content.
    tree.add_child(
        parent_id=primary_column.id,
        child=primary_heading,
    )

    tree.add_child(
        parent_id=primary_column.id,
        child=primary_text,
    )

    tree.add_child(
        parent_id=primary_column.id,
        child=primary_button,
    )

    # Add the secondary column's content.
    tree.add_child(
        parent_id=secondary_column.id,
        child=secondary_heading,
    )

    tree.add_child(
        parent_id=secondary_column.id,
        child=secondary_text,
    )

    return TemplateDefinition(
        identifier="content-two-column",
        name="Content — Two Column",
        kind=TemplateKind.SECTION,
        description=(
            "A two-column content section with a primary content area "
            "containing an action and a secondary supporting content area."
        ),
        tree=tree,
    )