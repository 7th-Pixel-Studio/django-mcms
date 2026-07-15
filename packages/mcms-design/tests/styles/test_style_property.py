import pytest

from mcms_design.exceptions import DesignValidationError
from mcms_design.styles.property import StyleProperty
from mcms_design.styles.values.primitives.color import ColorValue


def test_construct():
    property = StyleProperty(
        identifier="background.color",
        accepted_value_type=ColorValue,
    )

    assert property.identifier == "background.color"
    assert property.accepted_value_type is ColorValue


def test_construct_rejects_invalid_identifier():
    with pytest.raises(DesignValidationError):
        StyleProperty(
            identifier="background..color",
            accepted_value_type=ColorValue,
        )


def test_properties_are_equal():
    first = StyleProperty(
        identifier="background.color",
        accepted_value_type=ColorValue,
    )

    second = StyleProperty(
        identifier="background.color",
        accepted_value_type=ColorValue,
    )

    assert first == second


def test_properties_are_hashable():
    property = StyleProperty(
        identifier="background.color",
        accepted_value_type=ColorValue,
    )

    mapping = {
        property: ColorValue("#000000"),
    }

    assert property in mapping