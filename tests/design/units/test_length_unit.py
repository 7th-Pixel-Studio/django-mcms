from mcms.design.units.length import LengthUnit


def test_px_value():
    assert LengthUnit.PX.value == "px"


def test_rem_value():
    assert LengthUnit.REM.value == "rem"


def test_em_value():
    assert LengthUnit.EM.value == "em"


def test_vw_value():
    assert LengthUnit.VW.value == "vw"


def test_str_returns_value():
    assert str(LengthUnit.PX) == "px"
