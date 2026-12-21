"""
Menu component (built in, M12c).

Shows one of the site's menus (``MCMS Menus``), named by its identifier. The
renderer writes the menu's links as nested lists, with the current page
marked; the theme's CSS lays it out as a row on wide screens and behind a
menu button on narrow ones (with the bundled ``mcms_menu`` plugin).
"""

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.string.text import TextField

#: The component's identifier, which the renderer and the editor recognise.
MENU_COMPONENT = "menu"

#: The field naming the menu (its identifier).
MENU_FIELD = "menu"

#: The field with the menu's name for screen readers (``aria-label``).
MENU_LABEL_FIELD = "label"

#: The field with the text of the menu button on narrow screens.
MENU_TOGGLE_FIELD = "toggle_label"

MENU = Component(
    metadata=ComponentMetadata(
        identifier=MENU_COMPONENT,
        label="Menu",
        description=(
            "One of the site's menus (MCMS Menus), with the current page "
            "marked; a row on wide screens, a menu button on narrow ones."
        ),
        category="navigation",
    ),
    html_tag="nav",
    fields={
        MENU_FIELD: TextField(name=MENU_FIELD, required=True, default=""),
        MENU_LABEL_FIELD: TextField(
            name=MENU_LABEL_FIELD, required=False, default="Main menu"
        ),
        MENU_TOGGLE_FIELD: TextField(
            name=MENU_TOGGLE_FIELD, required=False, default="Menu"
        ),
    },
    attribute_fields={"aria-label": MENU_LABEL_FIELD},
)
