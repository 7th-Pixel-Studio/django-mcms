from django.db import models

from mcms_content.adapters.django.base import DjangoAdapterMixin
from mcms_content.adapters.django.builders.base import DjangoModelFieldBuilder
from mcms_content.fields.string.email import EmailField


class EmailModelBuilder(
    DjangoAdapterMixin,
    DjangoModelFieldBuilder
):
    """
    Django builder for EmailField.
    """

    identifier = "email"

    field_class = EmailField

    def build(
        self,
        field: EmailField,
    ) -> models.EmailField:
        return models.EmailField(
            max_length=field.max_length or 254,
            null=not field.required,
            blank=field.allow_blank,
            default=field.default,
            help_text=field.help_text,
        )