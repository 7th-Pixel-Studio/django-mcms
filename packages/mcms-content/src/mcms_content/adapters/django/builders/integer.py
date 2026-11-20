"""
Django builder for IntegerField.
"""

from django.db import models

from mcms_content.adapters.django.base import DjangoAdapterMixin
from mcms_content.adapters.django.builders.base import DjangoModelFieldBuilder
from mcms_content.fields.numeric.integer import IntegerField


class IntegerModelBuilder(
    DjangoAdapterMixin,
    DjangoModelFieldBuilder,
):
    """
    Builds Django model fields from MCMS IntegerField instances.
    """

    identifier = "integer"

    def build(
        self,
        field: IntegerField,
    ) -> models.IntegerField:
        """
        Build a Django IntegerField.
        """

        kwargs = self.common_kwargs(field)

        return models.IntegerField(**kwargs)
