from mcms.design.units.duration import DurationUnit


def test_ms_value():
    assert DurationUnit.MS.value == "ms"


def test_s_value():
    assert DurationUnit.S.value == "s"


def test_str_returns_value():
    assert str(DurationUnit.MS) == "ms"
