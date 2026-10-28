"""
Context data source resolver.
"""

from mcms_data.contexts import DataContext
from mcms_data.contexts.runtime import RuntimeDataContext
from mcms_data.expressions.base import DataExpression
from mcms_data.resolvers.base import DataSourceResolver

from mcms_data.retrieval.json import JsonModelDataRetriever

class JsonDataSourceResolver(DataSourceResolver):
    """
    Resolves data from an existing runtime context.
    """
    def __init__(self):
        self._reader = JsonModelDataRetriever()

    def resolve(
        self,
        context: DataContext,
        runtime_context: RuntimeDataContext,
    ) -> object:
        return self._reader.retrieve(context.source, query=context.query, runtime_context=runtime_context)