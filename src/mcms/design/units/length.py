"""Length (mcms.design.units)."""

from __future__ import annotations

from mcms.design.units.base import Unit


class LengthUnit(Unit):
    """
    Supported length units.
    """

    PX = "px"
    REM = "rem"
    EM = "em"
    PERCENT = "%"

    VW = "vw"
    VH = "vh"
    VMIN = "vmin"
    VMAX = "vmax"
    DVW = "dvw"
    DVH = "dvh"
    SVH = "svh"
    LVH = "lvh"
    CH = "ch"
    EX = "ex"
    CQW = "cqw"
    CQH = "cqh"
    CQI = "cqi"
    CQB = "cqb"
    FR = "fr"
