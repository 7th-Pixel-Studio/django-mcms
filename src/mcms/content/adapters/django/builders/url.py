"""
Django builder for URLField.
"""

from django.db import models

from mcms.content.adapters.django.base import DjangoAdapterMixin
from mcms.content.adapters.django.builders.base import DjangoModelFieldBuilder
from mcms.content.fields.string.url import URLField


class URLModelBuilder(
    DjangoAdapterMixin,
    DjangoModelFieldBuilder,
):
    """
    Builds Django model fields from MCMS URLField instances.
    """

    identifier = "text"

    def build(
        self,
        field: URLField,
    ) -> models.URLField:
        """
        Build a Django CharField.
        """

        kwargs = self.common_kwargs(field)

        kwargs["max_length"] = field.max_length if field.max_length is not None else 255

        return models.URLField(**kwargs)
