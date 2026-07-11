"""
Field registry for django-mcms.

This module defines the registry responsible for managing all available
MCMS field types. It extends the generic Registry implementation from
``mcms_core`` with behaviour specific to content fields.
"""

from typing import Any

from mcms_core.registry import Registry

from mcms_content.fields.base import Field
from mcms_content.exceptions import UnsupportedFieldError


class FieldRegistry(Registry[type[Field]]):
    """
    Registry for MCMS field types.

    Field types are registered using the identifier defined in their
    metadata.

    Example
    -------
    >>> registry = FieldRegistry()
    >>> registry.register(TextField)
    >>> field = registry.create("text", name="title")
    """

    def register(
        self,
        field_type: type[Field],
    ) -> None:
        """
        Register a field type.

        Parameters
        ----------
        field_type:
            The field class to register.
        """
        if not issubclass(field_type, Field):
            raise UnsupportedFieldError(
                f"{field_type!r} is not a Field subclass."
            )

        super().register(
            field_type.metadata.identifier,
            field_type,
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
        field_type = self.get(identifier)

        return field_type(**kwargs)