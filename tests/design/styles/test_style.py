from mcms.design.styles.style import Style
from mcms.design.styles.values.primitives.color import ColorValue


def test_construct_empty_style():
    style = Style()

    assert style.is_empty


def test_construct_with_properties():
    style = Style(
        properties={
            property: ColorValue("#ffffff"),
        },
    )

    assert not style.is_empty

    assert len(style.properties) == 1
