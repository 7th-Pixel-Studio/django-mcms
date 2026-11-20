"""
Context data source resolver.
"""

from mcms_data.contexts import DataContext
from mcms_data.contexts.runtime import RuntimeDataContext
from mcms_data.resolvers.base import DataSourceResolver
from mcms_data.expressions.resolver import DataValueResolver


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
