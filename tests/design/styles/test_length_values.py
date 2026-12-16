from mcms.design.styles.values.primitives.length import LengthValue
from mcms.design.units.length import LengthUnit


def test_construct():
    value = LengthValue(
        value=16,
        unit=LengthUnit.PX,
    )

    assert value.value == 16
    assert value.unit is LengthUnit.PX
