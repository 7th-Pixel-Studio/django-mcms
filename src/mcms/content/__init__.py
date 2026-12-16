"""
MCMS Core.

Shared functionality used throughout the Django MCMS framework.
"""

__version__: str = "0.1.0"

from mcms.content.fields.selection.base import Choice

from .exceptions import FieldValidationError, UnsupportedFieldError

__all__ = [
    "FieldValidationError",
    "UnsupportedFieldError",
    "Choice",
]
