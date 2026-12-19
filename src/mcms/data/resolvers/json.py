"""Data from a JSON file among the static files."""

from __future__ import annotations

from mcms.data.contexts.base import DataContext
from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.data.query import Query
from mcms.data.resolvers.base import DataSourceResolver
from mcms.data.retrieval.json import read_json_source


class JsonDataSourceResolver(DataSourceResolver):
    """Read the JSON file named by ``source`` and run the query on it."""

    def resolve(
        self, context: DataContext, runtime_context: RuntimeDataContext
    ) -> object:
        """Return the file's data, filtered by the query."""
        data = read_json_source(context.source)
        return Query.parse(context.query).run_on_items(data, runtime_context)
