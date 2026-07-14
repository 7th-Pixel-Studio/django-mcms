"""
MCMS Core.

Shared functionality used throughout the Django MCMS framework.
"""

__version__: str = "0.1.0"

from .exceptions import (
    FieldValidationError,
    UnsupportedFieldError
)

from .adapters.django.builders.richtext import RichTextField
from .adapters.django.builders.text import TextField
from .adapters.django.builders.url import URLField
from .adapters.django.builders.slug import SlugField
from .adapters.django.builders.email import EmailField
from .adapters.django.builders.code import CodeField
from .adapters.django.builders.long_text import LongTextField
from .adapters.django.builders.registry import ModelBuilderRegistry
from .adapters.django.adapter import DjangoModelFieldAdapter
from .adapters.django.base import DjangoAdapterMixin

__all__ = [
    "FieldValidationError",
    "UnsupportedFieldError",
    "TextField",
    "RichTextField"
    "URLField"
    "SlugField"
    "EmailField"
    "CodeField"
    "LongTextField"
    "ModelBuilderRegistry",
    "DjangoModelFieldAdapter",
    "DjangoAdapterMixin",
]