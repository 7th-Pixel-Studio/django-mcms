"""Data from the database, through registered data sources."""

from __future__ import annotations

from mcms.data.contexts.base import DataContext
from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.data.query import Query
from mcms.data.registry import DataRegistry
from mcms.data.resolvers.base import DataSourceResolver


class InternalDataSourceResolver(DataSourceResolver):
    """Run the context's query on the registered source named by ``source``."""

    def __init__(self, registry: DataRegistry) -> None:
        self._registry = registry

    def resolve(
        self, context: DataContext, runtime_context: RuntimeDataContext
    ) -> object:
        """Return records of the source (only allowed fields are visible)."""
        source = self._registry.get(context.source)
        return Query.parse(context.query).run_on_source(source, runtime_context)
