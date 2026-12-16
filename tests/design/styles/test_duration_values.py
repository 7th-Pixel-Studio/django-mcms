from mcms.design.styles.values.primitives.duration import DurationValue
from mcms.design.units.duration import DurationUnit


def test_construct():
    value = DurationValue(
        value=16,
        unit=DurationUnit.MS,
    )

    assert value.value == 16
    assert value.unit is DurationUnit.MS
