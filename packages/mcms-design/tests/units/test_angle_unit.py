from mcms_design.units.angle import AngleUnit


def test_deg_value():
    assert AngleUnit.DEG.value == "deg"


def test_rad_value():
    assert AngleUnit.RAD.value == "rad"


def test_grad_value():
    assert AngleUnit.GRAD.value == "grad"


def test_turn_value():
    assert AngleUnit.TURN.value == "turn"


def test_str_returns_value():
    assert str(AngleUnit.DEG) == "deg"
