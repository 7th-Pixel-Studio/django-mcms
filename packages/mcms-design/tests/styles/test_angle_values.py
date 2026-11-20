from mcms_design.styles.values.primitives.angle import AngleValue
from mcms_design.units.angle import AngleUnit


def test_construct():
    value = AngleValue(
        value=16,
        unit=AngleUnit.DEG,
    )

    assert value.value == 16
    assert value.unit is AngleUnit.DEG
