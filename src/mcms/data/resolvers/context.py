"""
Context data source resolver.
"""

from mcms.data.contexts.base import DataContext
from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.data.expressions.resolver import DataValueResolver
from mcms.data.resolvers.base import DataSourceResolver


class ContextDataSourceResolver(DataSourceResolver):
    """
    Resolves data from an existing runtime context.
    """

    def resolve(
        self,
        context: DataContext,
        runtime_context: RuntimeDataContext,
    ) -> object:
        resolver = DataValueResolver()
        return resolver.resolve(context.source, runtime_context)
