from __future__ import annotations

from mcms_design.units.base import Unit


class LengthUnit(Unit):
    """
    Supported length units.
    """

    PX = "px"
    REM = "rem"
    EM = "em"

    VW = "vw"
    VH = "vh"
    VMIN = "vmin"
    VMAX = "vmax"

    CH = "ch"
    EX = "ex"

    CM = "cm"
    MM = "mm"
    Q = "q"
    IN = "in"
    PC = "pc"
    PT = "pt"