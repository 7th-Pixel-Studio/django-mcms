"""
The data registry: every data source pages may read.

Register sources in your app's ``AppConfig.ready()``::

    from django.apps import apps

    registry = apps.get_app_config("mcms_data").data_registry
    registry.register("posts", Post, fields=["title", "slug", "summary"])

See :mod:`mcms.data.sources` for the options.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Sequence
from typing import Any

from django.db import models

from mcms.core.registry import Registry
from mcms.data.exceptions import UnsupportedDataModelError
from mcms.data.sources import DEFAULT_MAX_LIMIT, DataSource


class DataRegistry(Registry[DataSource]):
    """Registry of :class:`~mcms.data.sources.DataSource` by name."""

    def register(
        self,
        name: str,
        model: type[models.Model] | DataSource,
        *,
        fields: Iterable[str] | None = None,
        lookup_fields: Iterable[str] = (),
        queryset: Callable[[], models.QuerySet[Any]] | None = None,
        ordering: Sequence[str] = ("-pk",),
        max_limit: int = DEFAULT_MAX_LIMIT,
        label: str = "",
    ) -> None:
        """
        Register a data source under ``name``.

        Pass a ready :class:`DataSource`, or a model with its ``fields``
        allow-list (required: pages can read only the fields listed).

        Raises
        ------
        UnsupportedDataModelError
            If ``model`` is not a model, ``fields`` is missing, or an option
            names a field that is not allowed.
        RegistryItemAlreadyRegisteredError
            If ``name`` is taken.
        """
        if isinstance(model, DataSource):
            source = model
        else:
            if fields is None:
                raise UnsupportedDataModelError(
                    f"Data source '{name}' needs a 'fields' list: pages can read "
                    "only the fields you allow."
                )
            source = DataSource.create(
                model,
                fields=fields,
                lookup_fields=lookup_fields,
                queryset=queryset,
                ordering=ordering,
                max_limit=max_limit,
                label=label,
            )
        super().register(name, source)

    def describe(self) -> dict[str, dict[str, dict[str, str]]]:
        """Return each source's allowed fields and their types, for the editor."""
        return {name: source.describe() for name, source in self.items()}
