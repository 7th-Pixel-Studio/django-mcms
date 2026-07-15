from mcms_design.styles.property import StyleProperty

from mcms_design.styles.values.primitives.length import LengthValue
from mcms_design.styles.values.token_reference import TokenReference


WIDTH = StyleProperty(
    identifier="layout.width",
    accepted_value_type=(
        LengthValue,
        TokenReference,
    ),
)


HEIGHT = StyleProperty(
    identifier="layout.height",
    accepted_value_type=(
        LengthValue,
        TokenReference,
    ),
)


PADDING = StyleProperty(
    identifier="layout.padding",
    accepted_value_type=(
        LengthValue,
        TokenReference,
    ),
)


MARGIN = StyleProperty(
    identifier="layout.margin",
    accepted_value_type=(
        LengthValue,
        TokenReference,
    ),
)

LAYOUT_PROPERTIES = (
    WIDTH,
    HEIGHT,
    PADDING,
    MARGIN,
)