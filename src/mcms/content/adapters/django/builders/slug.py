"""
Django builder for SlugField.
"""

from django.db import models

from mcms.content.adapters.django.base import DjangoAdapterMixin
from mcms.content.adapters.django.builders.base import DjangoModelFieldBuilder
from mcms.content.fields.string.slug import SlugField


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

        kwargs["max_length"] = field.max_length if field.max_length is not None else 255

        return models.SlugField(**kwargs)
