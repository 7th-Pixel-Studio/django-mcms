"""
Django builder for RichTextField.
"""

from django.db import models

from mcms_content.adapters.django.base import DjangoAdapterMixin
from mcms_content.adapters.django.builders.base import DjangoModelFieldBuilder
from mcms_content.fields.string.richtext import RichTextField


class RichTextModelBuilder(
    DjangoAdapterMixin,
    DjangoModelFieldBuilder,
):
    """
    Builds Django model fields from MCMS RichTextField instances.
    """

    identifier = "rich_text"

    def build(
        self,
        field: RichTextField,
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