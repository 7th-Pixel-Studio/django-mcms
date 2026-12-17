"""Navigation Button component (built in)."""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.boolean import BooleanField
from mcms.content.fields.numeric.integer import IntegerField
from mcms.content.fields.selection.base import Choice
from mcms.content.fields.selection.choice import ChoiceField
from mcms.content.fields.string.text import TextField

NAVIGATION_DIRECTION_CHOICES = [
    Choice(
        value="previous",
        label="Previous",
    ),
    Choice(
        value="next",
        label="Next",
    ),
]

NAVIGATION_BUTTON = Component(
    metadata=ComponentMetadata(
        identifier="navigation_button",
        label="Navigation Button",
        description="A link for navigating between pages of a paginated collection.",
        category="navigation",
    ),
    html_tag="button",
    fields={
        "content": TextField(
            name="content",
            required=True,
            default="Next",
        ),
        "disabled": BooleanField(
            name="disabled",
            required=True,
            default=False,
        ),
        "data-key": TextField(
            name="key",
            required=True,
            default="post",
        ),
        "data-total": IntegerField(
            name="total",
            required=True,
            default=0,
        ),
        "data-direction": ChoiceField(
            name="direction",
            choices=[
                Choice(
                    value="previous",
                    label="Previous",
                ),
                Choice(
                    value="next",
                    label="Next",
                ),
            ],
            required=True,
            default="next",
        ),
    },
    content_field="content",
    attribute_fields={
        "data-direction": "data-direction",
        "data-key": "data-key",
        "data-total": "data-total",
        "disabled": "disabled",
    },
)
