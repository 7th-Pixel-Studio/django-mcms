"""Registration of the built-in components."""

from mcms.components.components.content.abbreviation import ABBREVIATION
from mcms.components.components.content.blockquote import BLOCKQUOTE
from mcms.components.components.content.break_component import BREAK
from mcms.components.components.content.code import CODE
from mcms.components.components.content.deleted import DELETED
from mcms.components.components.content.emphasis import EMPHASIS
from mcms.components.components.content.figcaption import FIGCAPTION
from mcms.components.components.content.figure import FIGURE
from mcms.components.components.content.heading import HEADING
from mcms.components.components.content.horizontal_rule import HORIZONTAL_RULE
from mcms.components.components.content.inserted import INSERTED
from mcms.components.components.content.link import LINK
from mcms.components.components.content.list import LIST
from mcms.components.components.content.list_item import LIST_ITEM
from mcms.components.components.content.mark import MARK
from mcms.components.components.content.paragraph import PARAGRAPH
from mcms.components.components.content.preformatted import PREFORMATTED
from mcms.components.components.content.small import SMALL
from mcms.components.components.content.span import SPAN
from mcms.components.components.content.strong import STRONG
from mcms.components.components.content.subscript import SUBSCRIPT
from mcms.components.components.content.superscript import SUPERSCRIPT
from mcms.components.components.content.time import TIME
from mcms.components.components.content.tooltip import TOOLTIP
from mcms.components.components.form.button import BUTTON
from mcms.components.components.form.data_list import DATA_LIST
from mcms.components.components.form.field_set import FIELD_SET
from mcms.components.components.form.form import FORM
from mcms.components.components.form.input import INPUT
from mcms.components.components.form.label import LABEL
from mcms.components.components.form.legend import LEGEND
from mcms.components.components.form.meter import METER
from mcms.components.components.form.option import OPTION
from mcms.components.components.form.output import OUTPUT
from mcms.components.components.form.select import SELECT
from mcms.components.components.form.text_area import TEXT_AREA
from mcms.components.components.layout.cluster import CLUSTER
from mcms.components.components.layout.column import COLUMN
from mcms.components.components.layout.container import CONTAINER
from mcms.components.components.layout.content import CONTENT
from mcms.components.components.layout.empty import EMPTY
from mcms.components.components.layout.grid import GRID
from mcms.components.components.layout.primary import PRIMARY
from mcms.components.components.layout.row import ROW
from mcms.components.components.layout.stack import STACK
from mcms.components.components.media.audio import AUDIO
from mcms.components.components.media.image import IMAGE
from mcms.components.components.media.video import VIDEO
from mcms.components.components.navigation.current_page import CURRENT_PAGE
from mcms.components.components.navigation.menu import MENU
from mcms.components.components.navigation.navigation_button import NAVIGATION_BUTTON
from mcms.components.components.popup.alert import ALERT
from mcms.components.components.popup.dialog import DIALOG
from mcms.components.components.popup.modal import MODAL
from mcms.components.components.popup.toast import TOAST
from mcms.components.components.structure.article import ARTICLE
from mcms.components.components.structure.avatar import AVATAR
from mcms.components.components.structure.badge import BADGE
from mcms.components.components.structure.caption import CAPTION
from mcms.components.components.structure.footer import FOOTER
from mcms.components.components.structure.header import HEADER
from mcms.components.components.structure.main import MAIN
from mcms.components.components.structure.navigation import NAVIGATION
from mcms.components.components.structure.section import SECTION
from mcms.components.components.structure.shared_section import SHARED_SECTION
from mcms.components.components.structure.sidebar import SIDEBAR
from mcms.components.components.structure.table import TABLE
from mcms.components.components.structure.table_body import TABLE_BODY
from mcms.components.components.structure.table_cell import TABLE_CELL
from mcms.components.components.structure.table_foot import TABLE_FOOT
from mcms.components.components.structure.table_head import TABLE_HEAD
from mcms.components.components.structure.table_header import TABLE_HEADER
from mcms.components.components.structure.table_row import TABLE_ROW
from mcms.components.registry import ComponentRegistry


def register_builtin_components(registry: ComponentRegistry) -> None:
    """
    Register the built-in components provided by the mcms-components package.
    """

    # Content components
    # registry.register_component(TEXT) # Removing Text so that Empty is the only non-renderable component
    registry.register_component(LINK)
    registry.register_component(HEADING)
    registry.register_component(PARAGRAPH)
    registry.register_component(LIST)
    registry.register_component(LIST_ITEM)
    registry.register_component(BLOCKQUOTE)
    registry.register_component(CODE)
    registry.register_component(PREFORMATTED)
    registry.register_component(SMALL)
    registry.register_component(EMPHASIS)
    registry.register_component(STRONG)
    registry.register_component(MARK)
    registry.register_component(HORIZONTAL_RULE)
    registry.register_component(BREAK)
    registry.register_component(FIGURE)
    registry.register_component(FIGCAPTION)
    registry.register_component(SUBSCRIPT)
    registry.register_component(SUPERSCRIPT)
    registry.register_component(DELETED)
    registry.register_component(INSERTED)
    registry.register_component(ABBREVIATION)
    registry.register_component(SPAN)
    registry.register_component(TIME)
    registry.register_component(TOOLTIP)

    # Media components
    registry.register_component(IMAGE)
    registry.register_component(VIDEO)
    registry.register_component(AUDIO)

    # Navigation components
    registry.register_component(NAVIGATION_BUTTON)
    registry.register_component(CURRENT_PAGE)
    registry.register_component(MENU)

    # Form components
    registry.register_component(BUTTON)
    registry.register_component(FORM)
    registry.register_component(LABEL)
    registry.register_component(INPUT)
    registry.register_component(TEXT_AREA)
    registry.register_component(SELECT)
    registry.register_component(OPTION)
    registry.register_component(FIELD_SET)
    registry.register_component(LEGEND)
    registry.register_component(DATA_LIST)
    registry.register_component(METER)
    registry.register_component(OUTPUT)

    # Layout components
    registry.register_component(CONTAINER)
    registry.register_component(GRID)
    registry.register_component(ROW)
    registry.register_component(COLUMN)
    registry.register_component(EMPTY)
    registry.register_component(CLUSTER)
    registry.register_component(STACK)
    registry.register_component(CONTENT)
    registry.register_component(PRIMARY)

    # Structure components
    registry.register_component(SECTION)
    registry.register_component(SHARED_SECTION)
    registry.register_component(ARTICLE)
    registry.register_component(SIDEBAR)
    registry.register_component(HEADER)
    registry.register_component(FOOTER)
    registry.register_component(NAVIGATION)
    registry.register_component(MAIN)
    registry.register_component(TABLE)
    registry.register_component(TABLE_HEAD)
    registry.register_component(TABLE_BODY)
    registry.register_component(TABLE_FOOT)
    registry.register_component(TABLE_ROW)
    registry.register_component(TABLE_HEADER)
    registry.register_component(TABLE_CELL)
    registry.register_component(CAPTION)
    registry.register_component(BADGE)
    registry.register_component(AVATAR)

    # Popup components
    registry.register_component(ALERT)
    registry.register_component(TOAST)
    registry.register_component(DIALOG)
    registry.register_component(MODAL)
