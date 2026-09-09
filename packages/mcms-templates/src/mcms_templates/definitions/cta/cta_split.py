from mcms_components.apps import MCMSComponentsConfig
from mcms_render import RenderNode, RenderTree

from mcms_templates.definition import TemplateDefinition
from mcms_templates.enums import TemplateKind


def create_cta_split() -> TemplateDefinition:
    """
    Create the split call-to-action template definition.

    The template is composed entirely from existing MCMS components.

    The resulting RenderTree has the following structure:

        Row
        ├── Column
        │   ├── Heading
        │   └── Text
        └── Button

    Returns:
        A fully initialized split call-to-action template definition.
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

    # Create the content column.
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

    # Initialize the render tree with the row as its root.
    tree = RenderTree(root=row)

    # Add the content column and CTA button to the root row.
    tree.add_child(
        parent_id=row.id,
        child=column,
    )

    tree.add_child(
        parent_id=row.id,
        child=button,
    )

    # Add the heading and supporting text to the content column.
    tree.add_child(
        parent_id=column.id,
        child=heading,
    )

    tree.add_child(
        parent_id=column.id,
        child=text,
    )

    return TemplateDefinition(
        identifier="cta-split",
        name="CTA — Split",
        kind=TemplateKind.SECTION,
        description=(
            "A split call-to-action section with supporting content "
            "and an action positioned alongside it."
        ),
        tree=tree,
    )