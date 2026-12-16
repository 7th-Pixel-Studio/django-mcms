"""Data context execution results."""

from __future__ import annotations

from dataclasses import dataclass

from mcms.data.contexts.runtime import RuntimeDataContext


@dataclass(frozen=True, slots=True)
class DataContextResult:
    """
    Runtime contexts produced by resolving a DataContext.

    A result may contain zero, one, or multiple runtime contexts.
    """

    contexts: tuple[RuntimeDataContext, ...]

    @classmethod
    def empty(cls) -> DataContextResult:
        """
        Create an empty result.
        """
        return cls(contexts=())

    @classmethod
    def single(
        cls,
        context: RuntimeDataContext,
    ) -> DataContextResult:
        """
        Create a result containing a single runtime context.
        """
        return cls(
            contexts=(context,),
        )

    @classmethod
    def multiple(
        cls,
        contexts: tuple[RuntimeDataContext, ...],
    ) -> DataContextResult:
        """
        Create a result containing multiple runtime contexts.
        """
        return cls(contexts=contexts)

    @property
    def is_empty(self) -> bool:
        """
        Return whether the result contains no contexts.
        """
        return not self.contexts

    @property
    def is_single(self) -> bool:
        """
        Return whether the result contains exactly one context.
        """
        return len(self.contexts) == 1

    @property
    def is_multiple(self) -> bool:
        """
        Return whether the result contains multiple contexts.
        """
        return len(self.contexts) > 1
