"""Django application configuration for :mod:`mcms.data`."""

from __future__ import annotations

from django.apps import AppConfig

from mcms.data.contexts.base import DataContextType
from mcms.data.contexts.executor import DataContextExecutor
from mcms.data.registry import DataRegistry
from mcms.data.resolvers.base import DataSourceResolver
from mcms.data.resolvers.context import ContextDataSourceResolver
from mcms.data.resolvers.internal import InternalDataSourceResolver
from mcms.data.resolvers.json import JsonDataSourceResolver
from mcms.data.resolvers.resolver import DataResolver


class MCMSDataConfig(AppConfig):
    """Creates the data registry and the data context executor."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "mcms.data"
    label = "mcms_data"

    def ready(self) -> None:
        """Create the registry (empty) and the executor."""
        self._data_registry = DataRegistry()
        self._data_context_executor = DataContextExecutor(
            resolver=DataResolver(
                resolvers=self._build_resolvers(),
            ),
        )

    def _build_resolvers(self) -> dict[DataContextType, DataSourceResolver]:
        return {
            DataContextType.INTERNAL: InternalDataSourceResolver(self._data_registry),
            DataContextType.CONTEXT: ContextDataSourceResolver(),
            DataContextType.JSON: JsonDataSourceResolver(),
        }

    @property
    def data_context_executor(self) -> DataContextExecutor:
        """Runs data contexts while pages render."""
        return self._data_context_executor

    @property
    def data_registry(self) -> DataRegistry:
        """The data sources pages may read; apps register theirs in ready()."""
        return self._data_registry
