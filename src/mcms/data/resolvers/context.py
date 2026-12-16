"""Data taken from data an ancestor already loaded (``--data.projects--``)."""

from __future__ import annotations

from mcms.data.contexts.base import DataContext
from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.data.expressions.resolver import DataValueResolver
from mcms.data.query import Query
from mcms.data.resolvers.base import DataSourceResolver


class ContextDataSourceResolver(DataSourceResolver):
    """Resolve ``source`` as an expression, then run the query on the result."""

    def __init__(self) -> None:
        self._values = DataValueResolver()

    def resolve(
        self, context: DataContext, runtime_context: RuntimeDataContext
    ) -> object:
        """Return the value of the source expression, filtered by the query."""
        value = self._values.resolve(context.source, runtime_context)
        return Query.parse(context.query).run_on_items(value, runtime_context)
