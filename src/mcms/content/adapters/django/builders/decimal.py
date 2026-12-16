"""
Django builder for DecimalField.
"""

from django.db import models

from mcms.content.adapters.django.base import DjangoAdapterMixin
from mcms.content.adapters.django.builders.base import DjangoModelFieldBuilder
from mcms.content.fields.numeric.decimal import DecimalField


class DecimalModelBuilder(
    DjangoAdapterMixin,
    DjangoModelFieldBuilder,
):
    """
    Builds Django model fields from MCMS DecimalField instances.
    """

    identifier = "decimal"

    def build(
        self,
        field: DecimalField,
    ) -> models.DecimalField:
        """
        Build a Django DecimalField.
        """

        kwargs = self.common_kwargs(field)

        return models.DecimalField(**kwargs)
