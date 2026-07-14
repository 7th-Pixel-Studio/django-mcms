from mcms_content.adapters.django.base import DjangoAdapterMixin
from mcms_content.adapters.django.builders.base import DjangoModelFieldBuilder

from mcms_content.fields.temporal.datetime import DateTimeField
from django.db import models

class DateTimeModelBuilder(
    DjangoAdapterMixin,
    DjangoModelFieldBuilder
):
    identifier = "datetime"

    field_class = DateTimeField

    def build(
        self,
        field: DateTimeField,
    ) -> models.Field:
        return models.DateTimeField(
            null=not field.required,
            blank=not field.required,
            unique=field.unique,
            default=field.default,
            help_text=field.help_text,
        )