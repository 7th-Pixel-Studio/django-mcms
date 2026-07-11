"""
MCMS Core.

Shared functionality used throughout the Django MCMS framework.
"""

__version__: str = "0.1.0"

from .exceptions import (
    FieldValidationError,
    UnsupportedFieldError
)

from .adapters.django.builders.text import TextField
from .adapters.django.builders.registry import ModelBuilderRegistry
from .adapters.django.adapter import DjangoModelFieldAdapter
from .adapters.django.base import DjangoAdapterMixin

__all__ = [
    "FieldValidationError",
    "UnsupportedFieldError",
    "TextField",
    "ModelBuilderRegistry",
    "DjangoModelFieldAdapter",
    "DjangoAdapterMixin",
]