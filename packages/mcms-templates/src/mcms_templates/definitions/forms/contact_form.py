"""
Built-in form templates.

This module defines reusable form-oriented templates for MCMS.
"""

from mcms_components.apps import MCMSComponentsConfig
from mcms_render import RenderNode, RenderTree

from mcms_templates.definition import TemplateDefinition
from mcms_templates.enums import TemplateKind


def create_contact_form() -> TemplateDefinition:
    """
    Create the contact form template definition.

    The template is composed entirely from existing MCMS components.

    The resulting RenderTree has the following structure:

        Column
        ├── Heading
        ├── Text
        └── Form
            ├── ...
            └── Button

    Returns:
        A fully initialized contact form template definition.
    """

    # Resolve the globally available component registry.
    component_registry = MCMSComponentsConfig.component_registry

    # Resolve the component definitions required by the template.
    column_definition = component_registry.get("column")
    heading_definition = component_registry.get("heading")
    text_definition = component_registry.get("paragraph")
    form_definition = component_registry.get("form")
    button_definition = component_registry.get("button")

    # Create the root column.
    column = RenderNode(
        component_id=column_definition,
    )

    # Create the section heading.
    heading = RenderNode(
        component_id=heading_definition,
        values={
            "level": 2,
            "content": "Get in Touch",
        },
    )

    # Create the section introduction.
    introduction = RenderNode(
        component_id=text_definition,
        values={
            "content": (
                "Have a question or want to work with us? "
                "Send us a message and we will get back to you."
            ),
        },
    )

    # Create the contact form.
    form = RenderNode(
        component_id=form_definition,
        values={
            "action": "#",
            "method": "post",
        },
    )

    # Create the submit button.
    submit_button = RenderNode(
        component_id=button_definition,
        values={
            "type": "submit",
            "content": "Send Message",
        },
    )

    # Initialize the render tree with the column as its root.
    tree = RenderTree(root=column)

    # Add the section content to the root column.
    tree.add_child(
        parent_id=column.id,
        child=heading,
    )

    tree.add_child(
        parent_id=column.id,
        child=introduction,
    )

    tree.add_child(
        parent_id=column.id,
        child=form,
    )

    # Add the submit button to the form.
    tree.add_child(
        parent_id=form.id,
        child=submit_button,
    )

    return TemplateDefinition(
        identifier="contact-form",
        name="Contact Form",
        kind=TemplateKind.SECTION,
        description=(
            "A contact section containing an introductory heading, "
            "supporting text, and a contact form."
        ),
        tree=tree,
    )