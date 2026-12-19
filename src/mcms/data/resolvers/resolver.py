"""Dispatching a data context to the resolver for its type."""

from __future__ import annotations

from collections.abc import Mapping

from mcms.data.contexts.base import DataContext, DataContextType
from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.data.exceptions import UnknownDataContextTypeError
from mcms.data.resolvers.base import DataSourceResolver


class DataResolver:
    """Dispatch data contexts to the resolver registered for their type."""

    def __init__(self, resolvers: Mapping[DataContextType, DataSourceResolver]) -> None:
        self._resolvers = dict(resolvers)

    def register(
        self, context_type: DataContextType, resolver: DataSourceResolver
    ) -> None:
        """Handle ``context_type`` with ``resolver`` (replacing any previous one)."""
        self._resolvers[context_type] = resolver

    def resolve(
        self, context: DataContext, runtime_context: RuntimeDataContext
    ) -> object:
        """
        Resolve ``context``.

        Raises
        ------
        UnknownDataContextTypeError
            If no resolver handles the context's type.
        """
        resolver = self._resolvers.get(context.type)
        if resolver is None:
            raise UnknownDataContextTypeError(
                f"No resolver is registered for data context type {context.type!r}."
            )
        return resolver.resolve(context, runtime_context)
