"""
Django builder for TimeField.
"""

from django.db import models

from mcms_content.adapters.django.builders.base import  DjangoModelFieldBuilder
from mcms_content.adapters.django.base import DjangoAdapterMixin
from mcms_content.fields.temporal.time import TimeField


class TimeModelBuilder(
    DjangoAdapterMixin,
    DjangoModelFieldBuilder
):
    """
    Builds Django TimeField instances.
    """

    identifier = "time"

    field_class = TimeField

    def build(
        self,
        field: TimeField,
    ) -> models.Field:
        return models.TimeField(
            null=not field.required,
            blank=not field.required,
            unique=field.unique,
            default=field.default,
            help_text=field.help_text,
        )