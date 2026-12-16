from django.db import models

from mcms.content.adapters.django.base import DjangoAdapterMixin
from mcms.content.adapters.django.builders.base import DjangoModelFieldBuilder
from mcms.content.fields.temporal.datetime import DateTimeField


class DateTimeModelBuilder(DjangoAdapterMixin, DjangoModelFieldBuilder):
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
