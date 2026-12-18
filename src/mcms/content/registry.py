"""
Field registry for django-mcms.

This module defines the registry responsible for managing all available
MCMS field types. It extends the generic Registry implementation from
``mcms.core`` with behaviour specific to content fields.
"""

from __future__ import annotations

from typing import Any

from mcms.content.exceptions import UnsupportedFieldError
from mcms.content.fields.base import Field
from mcms.core.registry import Registry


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

    def register(  # type: ignore[override]  # keyed by the field's identifier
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
            raise UnsupportedFieldError(f"{field_type!r} is not a Field subclass.")

        super().register(
            field_type.metadata.identifier,
            field_type,
        )

    def unregister(
        self,
        identifier: str,
    ) -> type[Field]:
        """
        Remove a field type from the registry and return it.

        Parameters
        ----------
        identifier:
            Identifier of the field type.
        """
        return super().unregister(identifier)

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


def register_builtin_fields(registry: FieldRegistry) -> None:
    """Register every built-in field type (text, number, choice, date…)."""
    from mcms.content import fields

    for name in fields.__all__:
        field_type = getattr(fields, name)
        if field_type.metadata.identifier not in registry:
            registry.register(field_type)
