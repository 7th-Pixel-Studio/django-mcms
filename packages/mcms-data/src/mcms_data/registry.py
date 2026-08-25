"""
Data registry for django-mcms.

This module defines the registry responsible for managing all available
MCMS field types. It extends the generic Registry implementation from
``mcms_core`` with behaviour specific to content fields.
"""

from typing import Any
from django.db import models

from mcms_core.registry import Registry

from mcms_content.fields.base import Field
from mcms_data.exceptions import UnsupportedDataModelError


class DataRegistry(Registry[type[models.Model]]):
    """
    Registry for MCMS field types.

    Field types are registered using the identifier defined in their
    metadata.

    Example
    -------
    >>> registry = DataRegistry()
    >>> registry.register(Posts)
    """

    def register(
        self,
        name: str,
        model: type[models.Model],
    ) -> None:
        """
        Register a Model type.

        Parameters
        ----------
        model:
            The field class to register.
        """
        if not issubclass(model, models.Model):
            raise UnsupportedDataModelError(
                f"{model!r} is not a Model subclass."
            )

        super().register(
            name,
            model,
        )

    def unregister(
        self,
        identifier: str,
    ) -> None:
        """
        Remove a field type from the registry.

        Parameters
        ----------
        identifier:
            Identifier of the field type.
        """
        super().unregister(identifier)

    def create(
        self,
        identifier: str,
        **kwargs: Any,
    ) -> Field:
        """
        Create a configured field instance.

        Parameters
        ----------
        identifier:
            Registered field identifier.

        **kwargs:
            Arguments forwarded to the field constructor.

        Returns
        -------
        Field
            A configured field instance.
        """
        model = self.get(identifier)

        return model(**kwargs)