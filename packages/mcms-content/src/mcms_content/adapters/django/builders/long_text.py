from django.db import models

from mcms_content.adapters.django.base import DjangoAdapterMixin
from mcms_content.adapters.django.builders.base import DjangoModelFieldBuilder
from mcms_content.fields.string.long_text import LongTextField


class LongTextModelBuilder(
    DjangoAdapterMixin,
    DjangoModelFieldBuilder
):
    """
    Django model builder for LongTextField.
    """

    identifier = "long_text"

    def build(self, field: LongTextField) -> models.Field:
        return models.TextField(
            null=not field.required,
            blank=field.allow_blank,
            default=field.default,
            help_text=field.help_text,
        )