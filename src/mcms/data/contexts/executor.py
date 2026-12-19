"""Running a node's data context and creating the scopes its subtree sees."""

from __future__ import annotations

from mcms.data.contexts.base import DataContext
from mcms.data.contexts.result import DataContextResult
from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.data.exceptions import DataNotFoundError
from mcms.data.resolvers.resolver import DataResolver


class DataContextExecutor:
    """
    Resolve a data context and create one runtime scope per result.

    A list result renders the node once per item; a single value renders it
    once; ``None`` (e.g. a lookup that found nothing) renders it not at all,
    unless the query says ``"required": true``: then
    :class:`~mcms.data.exceptions.DataNotFoundError` is raised and the page
    answers 404.
    """

    def __init__(self, resolver: DataResolver) -> None:
        self._resolver = resolver

    @property
    def resolver(self) -> DataResolver:
        """The resolver dispatching each context type; apps add types to it."""
        return self._resolver

    def execute(
        self, context: DataContext, runtime_context: RuntimeDataContext
    ) -> DataContextResult:
        """Resolve ``context`` within ``runtime_context``."""
        value = self._resolver.resolve(context, runtime_context)
        return self._create_result(context, value, runtime_context)

    def _create_result(
        self,
        context: DataContext,
        value: object,
        runtime_context: RuntimeDataContext,
    ) -> DataContextResult:
        if value is None or (isinstance(value, (list, tuple)) and not value):
            if (context.query or {}).get("required"):
                raise DataNotFoundError(
                    f"No data found for '{context.context}' (from {context.source})."
                )
        if value is None:
            return DataContextResult.empty()
        if isinstance(value, (list, tuple)):
            return DataContextResult.multiple(
                tuple(runtime_context.child(context.context, item) for item in value)
            )
        return DataContextResult.single(runtime_context.child(context.context, value))
