from mcms_components.components.content import (
    LINK,
    HEADING,
    PARAGRAPH,
    LIST,
    LIST_ITEM,
    BLOCKQUOTE,
    CODE,
    PREFORMATTED,
    SMALL,
    EMPHASIS,
    STRONG,
    MARK,
    HORIZONTAL_RULE,
    BREAK,
    FIGURE,
    FIGCAPTION,
    SUBSCRIPT,
    SUPERSCRIPT,
    DELETED,
    INSERTED,
    ABBREVIATION,
    SPAN,
    TIME,
    TOOLTIP,
)
from mcms_components.components.media import IMAGE, VIDEO, AUDIO
from mcms_components.components.navigation import (
    NAVIGATION_BUTTON,
    CURRENT_PAGE,
)
from mcms_components.components.form import (
    BUTTON,
    FORM,
    LABEL,
    INPUT,
    TEXT_AREA,
    SELECT,
    OPTION,
    FIELD_SET,
    LEGEND,
    DATA_LIST,
    METER,
    OUTPUT,
)

from mcms_components.components.layout import (
    CONTAINER,
    GRID,
    ROW,
    COLUMN,
    EMPTY,
    CLUSTER,
    STACK,
    CONTENT,
    PRIMARY,
)

from mcms_components.components.popup import ALERT, TOAST, DIALOG, MODAL

from mcms_components.components.structure import (
    SECTION,
    ARTICLE,
    SIDEBAR,
    HEADER,
    FOOTER,
    NAVIGATION,
    MAIN,
    TABLE,
    TABLE_HEAD,
    TABLE_BODY,
    TABLE_FOOT,
    TABLE_ROW,
    TABLE_HEADER,
    TABLE_CELL,
    CAPTION,
    BADGE,
    AVATAR,
)


from mcms_components.registry import ComponentRegistry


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
