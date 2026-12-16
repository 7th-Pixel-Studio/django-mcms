"""
Shared functionality for Django adapters.
"""

from typing import Any

from mcms.content.fields.base import Field


class DjangoAdapterMixin:
    """
    Provides helper methods shared by Django adapters.

    This mixin contains logic common to all Django representations,
    such as translating common MCMS field attributes into Django
    keyword arguments.
    """

    def common_kwargs(
        self,
        field: Field,
    ) -> dict[str, Any]:
        """
        Build Django keyword arguments common to most model fields.

        Parameters
        ----------
        field:
            MCMS field instance.

        Returns
        -------
        dict[str, Any]
            Django model field keyword arguments.
        """

        kwargs: dict[str, Any] = {
            "verbose_name": field.label,
            "blank": not field.required,
            "unique": field.unique,
        }

        if field.help_text is not None:
            kwargs["help_text"] = field.help_text

        if field.default is not None:
            kwargs["default"] = field.default

        return kwargs
