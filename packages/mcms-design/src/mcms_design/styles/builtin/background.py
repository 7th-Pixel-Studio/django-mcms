from mcms_design.styles.property import StyleProperty
from mcms_design.styles.values.primitives.color import ColorValue
from mcms_design.styles.values.token_reference import TokenReference


BACKGROUND_COLOR = StyleProperty(
    identifier="background.color",
    accepted_value_type=(
        ColorValue,
        TokenReference,
    ),
)

BACKGROUND_PROPERTIES = (
    BACKGROUND_COLOR,
)