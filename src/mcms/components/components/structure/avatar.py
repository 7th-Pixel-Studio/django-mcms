"""Avatar component (built in)."""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.selection.base import Choice
from mcms.content.fields.selection.choice import ChoiceField
from mcms.content.fields.string.text import TextField

AVATAR = Component(
    metadata=ComponentMetadata(
        identifier="avatar",
        label="Avatar",
        description="An image representing a person or entity.",
        category="display",
    ),
    html_tag="img",
    fields={
        "src": TextField(
            name="src",
            required=True,
        ),
        "alt": TextField(
            name="alt",
            required=True,
            default="",
        ),
        "width": TextField(
            name="width",
        ),
        "height": TextField(
            name="height",
        ),
        "loading": ChoiceField(
            name="loading",
            choices=[
                Choice(value="eager", label="Eager"),
                Choice(value="lazy", label="Lazy"),
            ],
            default="lazy",
        ),
    },
    attribute_fields={
        "src": "src",
        "alt": "alt",
        "width": "width",
        "height": "height",
        "loading": "loading",
    },
)
