from mcms_data.contexts.base import (
    DataContext,
    DataContextType,
)
from mcms_data.contexts.runtime import RuntimeDataContext
from mcms_data.resolvers.base import DataSourceResolver


class DataResolver:
    """
    Dispatches data contexts to their appropriate source resolver.
    """

    def __init__(
        self,
        resolvers: dict[
            DataContextType,
            DataSourceResolver,
        ],
    ) -> None:
        self._resolvers = resolvers

    def resolve(
        self,
        context: DataContext,
        runtime_context: RuntimeDataContext,
    ) -> object:
        try:
            resolver = self._resolvers.get(context.type)
        except KeyError as exc:
            raise ValueError(
                f"No resolver registered for "
                f"data context type {context.type!r}."
            ) from exc

        return resolver.resolve(
            context,
            runtime_context,
        )