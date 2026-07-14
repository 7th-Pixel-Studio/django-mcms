"""
Django builder for SlugField.
"""

from django.db import models

from mcms_content.adapters.django.base import DjangoAdapterMixin
from mcms_content.adapters.django.builders.base import DjangoModelFieldBuilder
from mcms_content.fields.string.slug import SlugField

class SlugModelBuilder(
    DjangoAdapterMixin,
    DjangoModelFieldBuilder,
):
    """
    Builds Django model fields from MCMS SlugField instances.
    """

    identifier = "text"

    def build(
        self,
        field: SlugField,
    ) -> models.SlugField:
        """
        Build a Django CharField.
        """

        kwargs = self.common_kwargs(field)

        kwargs["max_length"] = (
            field.max_length
            if field.max_length is not None
            else 255
        )

        return models.SlugField(**kwargs)