from mcms_design.styles.property import StyleProperty

from mcms_design.styles.values.primitives.color import ColorValue
from mcms_design.styles.values.primitives.length import LengthValue
from mcms_design.styles.values.token_reference import TokenReference


BORDER_COLOR = StyleProperty(
    identifier="border.color",
    accepted_value_type=(
        ColorValue,
        TokenReference,
    ),
)


BORDER_WIDTH = StyleProperty(
    identifier="border.width",
    accepted_value_type=(
        LengthValue,
        TokenReference,
    ),
)


BORDER_RADIUS = StyleProperty(
    identifier="border.radius",
    accepted_value_type=(
        LengthValue,
        TokenReference,
    ),
)

BORDER_PROPERTIES = (
    BORDER_COLOR,
    BORDER_RADIUS,
    BORDER_WIDTH,
)