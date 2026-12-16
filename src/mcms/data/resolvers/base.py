"""The interface every data source resolver implements."""

from __future__ import annotations

from abc import ABC, abstractmethod

from mcms.data.contexts.base import DataContext
from mcms.data.contexts.runtime import RuntimeDataContext


class DataSourceResolver(ABC):
    """Resolve one kind of data context into data."""

    @abstractmethod
    def resolve(
        self, context: DataContext, runtime_context: RuntimeDataContext
    ) -> object:
        """
        Return the data for ``context``.

        A list renders the node once per item, ``None`` not at all, anything
        else once.
        """
        raise NotImplementedError
