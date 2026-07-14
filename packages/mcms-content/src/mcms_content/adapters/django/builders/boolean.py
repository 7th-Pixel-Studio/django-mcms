from django.db import models

from mcms_content.fields.boolean import BooleanField

from mcms_content.adapters.django.builders.base import DjangoModelFieldBuilder
from mcms_content.adapters.django.base import DjangoAdapterMixin


class BooleanModelBuilder(
    DjangoAdapterMixin,
    DjangoModelFieldBuilder
):
    """
    Django builder for BooleanField.
    """

    identifier = "boolean"

    field_class = BooleanField

    def build(
        self,
        field: BooleanField,
    ) -> models.Field:
        return models.BooleanField(
            default=field.default,
            help_text=field.help_text,
        )