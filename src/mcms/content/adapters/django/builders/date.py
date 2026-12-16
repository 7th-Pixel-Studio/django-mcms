from django.db import models

from mcms.content.adapters.django.base import DjangoAdapterMixin
from mcms.content.adapters.django.builders.base import DjangoModelFieldBuilder
from mcms.content.fields.temporal.date import DateField


class DateModelBuilder(DjangoAdapterMixin, DjangoModelFieldBuilder):
    identifier = "date"

    field_class = DateField

    def build(
        self,
        field: DateField,
    ) -> models.Field:
        return models.DateField(
            null=not field.required,
            blank=not field.required,
            unique=field.unique,
            default=field.default,
            help_text=field.help_text,
        )
