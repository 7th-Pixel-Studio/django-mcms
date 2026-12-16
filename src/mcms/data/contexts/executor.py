from django.db.models import QuerySet

from mcms.data.contexts.base import DataContext
from mcms.data.contexts.result import DataContextResult
from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.data.resolvers.resolver import DataResolver


class DataContextExecutor:
    """
    Resolves a data context and creates runtime contexts
    for its descendants.
    """

    def __init__(
        self,
        resolver: DataResolver,
    ) -> None:
        self._resolver = resolver

    def execute(
        self,
        context: DataContext,
        runtime_context: RuntimeDataContext,
    ) -> DataContextResult:
        value = self._resolver.resolve(
            context,
            runtime_context,
        )

        return self._create_result(
            context,
            value,
            runtime_context,
        )

    def _create_result(
        self,
        context: DataContext,
        value: object,
        runtime_context: RuntimeDataContext,
    ) -> DataContextResult:
        if value is None:
            return DataContextResult.empty()

        if self._is_collection(value):
            contexts = tuple(
                runtime_context.child(
                    context.context,
                    item,
                )
                for item in value
            )

            return DataContextResult.multiple(
                contexts,
            )

        return DataContextResult.single(
            runtime_context.child(
                context.context,
                value,
            ),
        )

    @staticmethod
    def _is_collection(value: object) -> bool:
        return isinstance(
            value,
            (list, tuple, QuerySet),
        )
