"""Angle (mcms.design.units)."""

from mcms.design.units.base import Unit


class AngleUnit(Unit):
    """
    Supported angle units.
    """

    DEG = "deg"
    RAD = "rad"
    GRAD = "grad"
    TURN = "turn"
