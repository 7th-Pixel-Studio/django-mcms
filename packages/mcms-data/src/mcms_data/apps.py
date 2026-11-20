from django.apps import AppConfig

from mcms_data.contexts.executor import DataContextExecutor
from mcms_data.resolvers.resolver import DataResolver
from mcms_data.contexts.base import DataContextType

from mcms_data.resolvers.internal import InternalDataSourceResolver
from mcms_data.resolvers.context import ContextDataSourceResolver
from mcms_data.resolvers.json import JsonDataSourceResolver
from mcms_data.registry import DataRegistry


class MCMSDataConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "mcms_data"

    def ready(self) -> None:
        self._data_registry = DataRegistry()
        self._data_context_executor = DataContextExecutor(
            resolver=DataResolver(
                resolvers=self._build_resolvers(),
            ),
        )

    def _build_resolvers(self):
        return {
            DataContextType.INTERNAL: InternalDataSourceResolver(self._data_registry),
            DataContextType.CONTEXT: ContextDataSourceResolver(),
            DataContextType.JSON: JsonDataSourceResolver(),
        }

    @property
    def data_context_executor(self) -> DataContextExecutor:
        return self._data_context_executor

    @property
    def data_registry(self) -> DataRegistry:
        return self._data_registry
