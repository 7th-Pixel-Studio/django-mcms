"""The ``mcms.design`` package."""

from mcms.design.context import DesignContext
from mcms.design.exceptions import DesignValidationError
from mcms.design.manager import DesignManager
from mcms.design.styles.style import Style
from mcms.design.styles.values.primitives.color import ColorValue

__version__: str = "0.1.0"

__all__ = [
    "ColorValue",
    "DesignValidationError",
    "Style",
    "DesignContext",
    "DesignManager",
]
