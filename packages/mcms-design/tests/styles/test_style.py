from mcms_design.styles.style import Style
from mcms_design.styles.values.primitives.color import ColorValue
from mcms_design.styles.property import StyleProperty

def test_construct_empty_style():
    style = Style()

    assert style.is_empty


def test_construct_with_properties():
    property = StyleProperty(
        identifier="background.color",
        accepted_value_type=ColorValue,
    )

    style = Style(
        properties={
            property: ColorValue("#ffffff"),
        },
    )

    assert not style.is_empty

    assert len(style.properties) == 1