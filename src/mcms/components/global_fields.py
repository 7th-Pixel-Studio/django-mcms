"""
Fields every component has, whatever its type.

* ``id``: the node's id, rendered as the ``id`` attribute.
* ``no_translate``: when true, the element gets ``translate="no"`` so browser
  and online translators leave it alone (brand names, code, addresses).
* ``variant``: only for components that declare variants
  (:attr:`ComponentMetadata.variants`); a choice of those variants. The
  element gets the class ``<component>--<variant>``, which themes style
  (``"button--secondary": {...}``).
"""

from __future__ import annotations

from mcms.content.fields.base import Field
from mcms.content.fields.boolean import BooleanField
from mcms.content.fields.selection.base import Choice
from mcms.content.fields.selection.choice import ChoiceField
from mcms.content.fields.string.text import TextField

#: Name of the variant field.
VARIANT_FIELD = "variant"
#: Name of the "do not translate" field.
NO_TRANSLATE_FIELD = "no_translate"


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
    return {"id": "id"}
