"""
Django builder for TextField.
"""

from django.db import models

from mcms_content.adapters.django.base import (
    DjangoAdapterMixin,
)
from mcms_content.adapters.django.builders.base import (
    DjangoModelFieldBuilder,
)
from mcms_content.fields.text import TextField


class TextModelBuilder(
    DjangoAdapterMixin,
    DjangoModelFieldBuilder,
):
    """
    Builds Django model fields from MCMS TextField instances.
    """

    identifier = "text"

    def build(
        self,
        field: TextField,
    ) -> models.CharField:
        """
        Build a Django CharField.
        """

        kwargs = self.common_kwargs(field)

        kwargs["max_length"] = (
            field.max_length
            if field.max_length is not None
            else 255
        )

        return models.CharField(**kwargs)