from mcms_components.components.content import (
    TEXT,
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
    TOOLTIP
)
from mcms_components.components.media import (
    IMAGE,
    VIDEO,
    AUDIO
)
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
    OUTPUT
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
    PRIMARY
)

from mcms_components.components.feedback import (
    ALERT,
    TOAST,
)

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
    DIALOG,
    MODAL
)


from mcms_components.registry import ComponentRegistry


def register_builtin_components(
        registry: ComponentRegistry
) -> None:
    """
    Register the built-in components provided by the mcms-components package.
    """

    # Content components
    # registry.register(TEXT) # Removing Text so that Empty is the only non-renderable component
    registry.register(LINK)
    registry.register(HEADING)
    registry.register(PARAGRAPH)
    registry.register(LIST)
    registry.register(LIST_ITEM)
    registry.register(BLOCKQUOTE)
    registry.register(CODE)
    registry.register(PREFORMATTED)
    registry.register(SMALL)
    registry.register(EMPHASIS)
    registry.register(STRONG)
    registry.register(MARK)
    registry.register(HORIZONTAL_RULE)
    registry.register(BREAK)
    registry.register(FIGURE)
    registry.register(FIGCAPTION)
    registry.register(SUBSCRIPT)
    registry.register(SUPERSCRIPT)
    registry.register(DELETED)
    registry.register(INSERTED)
    registry.register(ABBREVIATION)
    registry.register(SPAN)
    registry.register(TIME)
    registry.register(TOOLTIP)

    # Media components
    registry.register(IMAGE)
    registry.register(VIDEO)
    registry.register(AUDIO)

    # Navigation components
    registry.register(NAVIGATION_BUTTON)
    registry.register(CURRENT_PAGE)

    # Form components
    registry.register(BUTTON)
    registry.register(FORM)
    registry.register(LABEL)
    registry.register(INPUT)
    registry.register(TEXT_AREA)
    registry.register(SELECT)
    registry.register(OPTION)
    registry.register(FIELD_SET)
    registry.register(LEGEND)
    registry.register(DATA_LIST)
    registry.register(METER)
    registry.register(OUTPUT)

    # Layout components
    registry.register(CONTAINER)
    registry.register(GRID)
    registry.register(ROW)
    registry.register(COLUMN)
    registry.register(EMPTY)
    registry.register(CLUSTER)
    registry.register(STACK)
    registry.register(CONTENT)
    registry.register(PRIMARY)

    # Structure components
    registry.register(SECTION)
    registry.register(ARTICLE)
    registry.register(SIDEBAR)
    registry.register(HEADER)
    registry.register(FOOTER)
    registry.register(NAVIGATION)
    registry.register(MAIN)
    registry.register(TABLE)
    registry.register(TABLE_HEAD)
    registry.register(TABLE_BODY)
    registry.register(TABLE_FOOT)
    registry.register(TABLE_ROW)
    registry.register(TABLE_HEADER)
    registry.register(TABLE_CELL)
    registry.register(CAPTION)
    registry.register(BADGE)
    registry.register(AVATAR)
    registry.register(DIALOG)
    registry.register(MODAL)

    #Feedback components
    registry.register(ALERT)
    registry.register(TOAST)

