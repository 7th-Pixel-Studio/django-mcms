"""
Fields every component has, whatever its type.

* ``id``: the node's id, rendered as the ``id`` attribute.
* ``no_translate``: when true, the element gets ``translate="no"`` so browser
  and online translators leave it alone (brand names, code, addresses).
* ``variant``: only for components that declare variants
  (:attr:`ComponentMetadata.variants`); a choice of those variants. The
  element gets the class ``<component>--<variant>``, which themes style
  (``"button--secondary": {...}``).
* ``motion``, ``motion_trigger``, ``motion_duration``, ``motion_delay``: the
  element's animation (M8): one of the theme's animations, when it plays
  (scrolled into view, on load, or in a loop), and optionally its duration
  and delay (``600ms``, ``0.2s``). See :mod:`mcms.design.motion`. The editor
  shows them in their own **Animation** section.
* ``access``, ``access_groups``, ``access_field``, ``access_operator``,
  ``access_value``: who sees the element (M10): everyone (the default),
  guests, signed-in visitors, staff, members of groups (names separated by
  commas), or visitors whose viewer field matches a condition. See
  :mod:`mcms.core.access`. The editor shows them in an **Access** section.
* ``plugin``, ``plugin_options`` (M13b): a plugin's hook on the element,
  written as ``data-mcms-plugin`` and ``data-mcms-plugin-options``. Plugin
  templates set them (``countdown``, ``end=2027-01-01T09:00``) so the
  plugin's script finds its elements; plugins cannot add classes or
  components of their own.
"""

from __future__ import annotations

from mcms.content.fields.base import Field
from mcms.content.fields.boolean import BooleanField
from mcms.content.fields.selection.base import Choice
from mcms.content.fields.selection.choice import ChoiceField
from mcms.content.fields.string.text import TextField
from mcms.core.access import AUDIENCE_LABELS, OPERATOR_LABELS

#: Name of the variant field.
VARIANT_FIELD = "variant"
#: Name of the "do not translate" field.
NO_TRANSLATE_FIELD = "no_translate"
#: Names of the animation fields.
MOTION_FIELD = "motion"
MOTION_TRIGGER_FIELD = "motion_trigger"
MOTION_DURATION_FIELD = "motion_duration"
MOTION_DELAY_FIELD = "motion_delay"
#: Every animation field (the editor shows them apart from the others).
MOTION_FIELDS = (
    MOTION_FIELD,
    MOTION_TRIGGER_FIELD,
    MOTION_DURATION_FIELD,
    MOTION_DELAY_FIELD,
)
#: Names of the access fields.
ACCESS_FIELD = "access"
ACCESS_FIELDS = (
    ACCESS_FIELD,
    "access_groups",
    "access_field",
    "access_operator",
    "access_value",
)
#: Names of the plugin hook fields, and their attributes.
PLUGIN_FIELD = "plugin"
PLUGIN_OPTIONS_FIELD = "plugin_options"
PLUGIN_ATTRIBUTE = "data-mcms-plugin"
PLUGIN_OPTIONS_ATTRIBUTE = "data-mcms-plugin-options"
#: Labels of the triggers (mcms.design.motion.MOTION_TRIGGERS).
MOTION_TRIGGER_LABELS = {
    "in-view": "When scrolled into view",
    "load": "When the page loads",
    "loop": "Repeat continuously",
}


def get_global_fields(variants: tuple[str, ...] = ()) -> dict[str, Field]:
    """Return the fields added to every component (``variant`` only with variants)."""
    fields: dict[str, Field] = {
        "id": TextField(name="id", required=False, default=""),
        NO_TRANSLATE_FIELD: BooleanField(
            name=NO_TRANSLATE_FIELD,
            label="Do not translate",
            required=False,
            default=False,
            help_text="Ask translation tools to leave this text as it is.",
        ),
        MOTION_FIELD: TextField(
            name=MOTION_FIELD,
            label="Animation",
            required=False,
            default="",
            help_text="One of the theme's animations; empty for none.",
        ),
        MOTION_TRIGGER_FIELD: ChoiceField(
            name=MOTION_TRIGGER_FIELD,
            label="Plays",
            choices=[
                Choice(value, label) for value, label in MOTION_TRIGGER_LABELS.items()
            ],
            required=False,
            default="in-view",
        ),
        MOTION_DURATION_FIELD: TextField(
            name=MOTION_DURATION_FIELD,
            label="Duration",
            required=False,
            default="",
            help_text="600ms or 0.6s; empty for the theme's.",
        ),
        MOTION_DELAY_FIELD: TextField(
            name=MOTION_DELAY_FIELD,
            label="Delay",
            required=False,
            default="",
            help_text="150ms or 0.15s; empty for none.",
        ),
        ACCESS_FIELD: ChoiceField(
            name=ACCESS_FIELD,
            label="Who sees it",
            choices=[
                Choice(str(value), label) for value, label in AUDIENCE_LABELS.items()
            ],
            required=False,
            default="everyone",
        ),
        "access_groups": TextField(
            name="access_groups",
            label="Groups",
            required=False,
            default="",
            help_text="Group names, separated by commas (any one is enough).",
        ),
        "access_field": TextField(
            name="access_field",
            label="Viewer field",
            required=False,
            default="",
            help_text="A field of the viewer, e.g. tier.",
        ),
        "access_operator": ChoiceField(
            name="access_operator",
            label="Comparison",
            choices=[
                Choice(str(value), label) for value, label in OPERATOR_LABELS.items()
            ],
            required=False,
            default="equals",
        ),
        "access_value": TextField(
            name="access_value",
            label="Value",
            required=False,
            default="",
            help_text="gold; gold, platinum for 'is one of'; a number for 'at least'.",
        ),
        PLUGIN_FIELD: TextField(
            name=PLUGIN_FIELD,
            label="Plugin",
            required=False,
            # None: new elements get no empty data-mcms-plugin attribute.
            default=None,
            max_length=100,
            help_text="The plugin that works with this element, e.g. countdown "
            "(set by plugin templates).",
        ),
        PLUGIN_OPTIONS_FIELD: TextField(
            name=PLUGIN_OPTIONS_FIELD,
            label="Plugin options",
            required=False,
            default=None,
            max_length=1000,
            help_text="Options for that plugin, as its documentation says, "
            "e.g. end=2027-01-01T09:00.",
        ),
    }
    if variants:
        fields[VARIANT_FIELD] = ChoiceField(
            name=VARIANT_FIELD,
            label="Variant",
            choices=[
                Choice("", "Default"),
                *(Choice(name, name.title()) for name in variants),
            ],
            required=False,
            default="",
        )
    return fields


def get_global_attribute_fields() -> dict[str, str]:
    """Return the HTML attributes every component renders from its fields."""
    return {
        "id": "id",
        PLUGIN_ATTRIBUTE: PLUGIN_FIELD,
        PLUGIN_OPTIONS_ATTRIBUTE: PLUGIN_OPTIONS_FIELD,
    }
