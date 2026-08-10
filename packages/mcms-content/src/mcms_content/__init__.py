"""
MCMS Core.

Shared functionality used throughout the Django MCMS framework.
"""

__version__: str = "0.1.0"

from .exceptions import (
    FieldValidationError,
    UnsupportedFieldError
)

from mcms_content.adapters.django.builders.registry import ModelBuilderRegistry
from mcms_content.fields.selection.base import Choice

__all__ = [
    "FieldValidationError",
    "UnsupportedFieldError",
    "ModelBuilderRegistry",
    "Choice",
]