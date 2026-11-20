"""
Django builder for FloatField.
"""

from django.db import models

from mcms_content.adapters.django.base import DjangoAdapterMixin
from mcms_content.adapters.django.builders.base import DjangoModelFieldBuilder
from mcms_content.fields.numeric.float import FloatField


class FloatModelBuilder(
    DjangoAdapterMixin,
    DjangoModelFieldBuilder,
):
    """
    Builds Django model fields from MCMS FloatField instances.
    """

    identifier = "float"

    def build(
        self,
        field: FloatField,
    ) -> models.FloatField:
        """
        Build a Django FloatField.
        """

        kwargs = self.common_kwargs(field)

        return models.FloatField(**kwargs)
