from mcms_design.styles.builtin import STYLE_PROPERTIES
from mcms_design.styles.registry import StylePropertyRegistry


def register_style_properties(
    registry: StylePropertyRegistry,
) -> None:
    for property in STYLE_PROPERTIES:
        registry.register(property)