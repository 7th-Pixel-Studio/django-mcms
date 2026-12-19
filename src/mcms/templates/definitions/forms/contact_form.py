"""
Built-in form templates.

This module defines reusable form-oriented templates for MCMS.
"""

from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree
from mcms.templates.definition import TemplateDefinition
from mcms.templates.enums import TemplateKind

#: Where the contact form posts: the built-in ``store`` form handler, which
#: keeps submissions (admin: MCMS Pages › Form submissions).
CONTACT_FORM_ACTION = "/forms/store/"


def create_contact_form() -> TemplateDefinition:
    """
    Create the contact form template definition.

    A working form (C77): it posts to the ``store`` handler, names itself
    ``contact`` (hidden ``form`` field) and asks for a name, an e-mail address
    and a message, all required. Before, it posted to ``#`` (the page, which
    does not accept posts) and had no fields.

    The resulting RenderTree has the following structure::

        Column
        ├── Heading
        ├── Paragraph
        └── Form (post → /forms/store/)
            ├── Input (hidden: form = contact)
            ├── Label ── Input (name)
            ├── Label ── Input (email)
            ├── Label ── Text area (message)
            └── Button (submit)
    """
    column = RenderNode(component_id="column")
    tree = RenderTree(root=column)

    tree.add_child(
        column.id,
        RenderNode("heading", {"level": 2, "content": "Get in Touch"}),
    )
    tree.add_child(
        column.id,
        RenderNode(
            "paragraph",
            {
                "content": (
                    "Have a question or want to work with us? "
                    "Send us a message and we will get back to you."
                ),
            },
        ),
    )

    form = RenderNode(
        "form",
        {"action": CONTACT_FORM_ACTION, "method": "post", "name": "contact"},
    )
    tree.add_child(column.id, form)
    tree.add_child(
        form.id,
        RenderNode("input", {"type": "hidden", "name": "form", "value": "contact"}),
    )

    # Each field sits inside its label, which ties them together without
    # element ids (a template's nodes get new ids when it is added).
    fields = (
        (
            "Your name",
            RenderNode(
                "input",
                {
                    "type": "text",
                    "name": "name",
                    "required": True,
                    "autocomplete": "name",
                },
            ),
        ),
        (
            "E-mail address",
            RenderNode(
                "input",
                {
                    "type": "email",
                    "name": "email",
                    "required": True,
                    "autocomplete": "email",
                },
            ),
        ),
        (
            "Message",
            RenderNode("text_area", {"name": "message", "required": True, "rows": 5}),
        ),
    )
    for text, field in fields:
        label = RenderNode("label", {"content": text})
        tree.add_child(form.id, label)
        tree.add_child(label.id, field)

    tree.add_child(
        form.id,
        RenderNode("button", {"type": "submit", "content": "Send Message"}),
    )

    return TemplateDefinition(
        identifier="contact-form",
        name="Contact Form",
        kind=TemplateKind.SECTION,
        description=(
            "A contact section with a heading, a short text and a working "
            "form (name, e-mail, message) whose submissions are stored."
        ),
        tree=tree,
    )
