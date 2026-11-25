"""
Django model field adapter.
"""

#TODO Convert this Model Field Adabler to Accept Django Model Fields then Produce MCMS Fields

from django.db import models

from mcms_content.adapters.base import FieldAdapter
from mcms_content.adapters.django.builders.registry import (
    ModelBuilderRegistry,
)
from mcms_content.fields.base import Field


class DjangoModelFieldAdapter(
    FieldAdapter[models.Field],
):
    """
    Adapts MCMS fields into Django model fields.

    The adapter delegates the construction of Django model fields
    to registered builders.
    """

    def __init__(
        self,
        registry: ModelBuilderRegistry,
    ) -> None:
        """
        Initialise the adapter.

        Parameters
        ----------
        registry:
            Registry containing Django model field builders.
        """

        self._registry = registry

    def adapt(
        self,
        field: Field,
    ) -> models.Field:
        """
        Adapt an MCMS field into a Django model field.

        Parameters
        ----------
        field:
            MCMS field instance.

        Returns
        -------
        models.Field
            Django model field.
        """

        builder = self._registry.create(
            field.identifier,
        )

        return builder.build(field)
