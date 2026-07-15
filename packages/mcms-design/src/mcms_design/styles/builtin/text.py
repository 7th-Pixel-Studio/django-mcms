from mcms_design.styles.property import StyleProperty

from mcms_design.styles.values.primitives.color import ColorValue
from mcms_design.styles.values.primitives.length import LengthValue
from mcms_design.styles.values.literal import LiteralValue
from mcms_design.styles.values.token_reference import TokenReference


TEXT_COLOR = StyleProperty(
    identifier="text.color",
    accepted_value_type=(
        ColorValue,
        TokenReference,
    ),
)


TEXT_SIZE = StyleProperty(
    identifier="text.size",
    accepted_value_type=(
        LengthValue,
        TokenReference,
    ),
)


TEXT_WEIGHT = StyleProperty(
    identifier="text.weight",
    accepted_value_type=(
        LiteralValue,
        TokenReference,
    ),
)

TEXT_PROPERTIES = (
    TEXT_COLOR,
    TEXT_SIZE,
    TEXT_WEIGHT,
)