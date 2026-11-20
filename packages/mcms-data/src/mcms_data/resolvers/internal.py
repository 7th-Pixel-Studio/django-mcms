"""
Internal data source resolver.
"""

from mcms_data.contexts import DataContext
from mcms_data.contexts.runtime import RuntimeDataContext
from mcms_data.registry import DataRegistry
from mcms_data.resolvers.base import DataSourceResolver
from mcms_data.retrieval.django import DjangoModelDataRetriever


class InternalDataSourceResolver(DataSourceResolver):
    """
    Resolves data from internally registered sources.
    """

    def __init__(
        self,
        registry: DataRegistry,
    ) -> None:
        self._registry = registry
        self._retriever = DjangoModelDataRetriever()

    def resolve(
        self,
        context: DataContext,
        runtime_context: RuntimeDataContext,
    ) -> object:
        source = self._registry.get(
            context.source,
        )

        return self._retriever.retrieve(
            source, query=context.query, runtime_context=runtime_context
        )
