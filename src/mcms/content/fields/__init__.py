"""The MCMS field types: what a component value or content attribute can hold."""

from mcms.content.fields.boolean import BooleanField
from mcms.content.fields.numeric.decimal import DecimalField
from mcms.content.fields.numeric.float import FloatField
from mcms.content.fields.numeric.integer import IntegerField
from mcms.content.fields.objects.dict import DictField
from mcms.content.fields.selection.choice import ChoiceField
from mcms.content.fields.selection.multiple_choice import MultipleChoiceField
from mcms.content.fields.string.code import CodeField
from mcms.content.fields.string.color import ColorField
from mcms.content.fields.string.email import EmailField
from mcms.content.fields.string.long_text import LongTextField
from mcms.content.fields.string.richtext import RichTextField
from mcms.content.fields.string.slug import SlugField
from mcms.content.fields.string.text import TextField
from mcms.content.fields.string.url import URLField
from mcms.content.fields.temporal.date import DateField
from mcms.content.fields.temporal.datetime import DateTimeField
from mcms.content.fields.temporal.time import TimeField

__all__ = [
    # String fields
    "TextField",
    "RichTextField",
    "URLField",
    "SlugField",
    "EmailField",
    "CodeField",
    "LongTextField",
    "ColorField",
    # Object Fields
    "DictField",
    # Choice fields
    "ChoiceField",
    "MultipleChoiceField",
    # Boolean fields
    "BooleanField",
    # Numeric fields
    "IntegerField",
    "DecimalField",
    "FloatField",
    # Temporal fields
    "DateField",
    "TimeField",
    "DateTimeField",
]
