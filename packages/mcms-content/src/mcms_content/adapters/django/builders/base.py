"""
Base Django model field builder.

Builders translate MCMS field definitions into Django model fields.
"""

from abc import ABC, abstractmethod
from typing import ClassVar

from django.db import models

from mcms_content.fields.base import Field


class DjangoModelFieldBuilder(ABC):
    """
    Base class for Django model field builders.

    A model field builder is responsible for converting a single MCMS
    field type into its equivalent Django model field.
    """

    #: Identifier of the field supported by this builder.
    identifier: ClassVar[str]

    @abstractmethod
    def build(
        self,
        field: Field,
    ) -> models.Field:
        """
        Build a Django model field.

        Parameters
        ----------
        field:
            MCMS field instance.

        Returns
        -------
        models.Field
            Equivalent Django model field.
        """
        raise NotImplementedError
