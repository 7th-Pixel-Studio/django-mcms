from mcms_design.styles.property import StyleProperty
from mcms_design.styles.registry import StylePropertyRegistry
from mcms_design.styles.values.primitives.color import ColorValue


def test_register_property():
    registry = StylePropertyRegistry()

    property = StyleProperty(
        identifier="background.color",
        accepted_value_type=ColorValue,
    )

    registry.register(property)

    assert registry.get("background.color") is property