"""
Base data source resolver.
"""

from abc import ABC, abstractmethod

from mcms.data.contexts.base import DataContext
from mcms.data.contexts.runtime import RuntimeDataContext


class DataSourceResolver(ABC):
    """
    Resolves a DataContext into runtime data.
    """

    @abstractmethod
    def resolve(
        self,
        context: DataContext,
        runtime_context: RuntimeDataContext,
    ) -> object:
        """
        Resolve a data context.

        Parameters
        ----------
        context:
            Declarative data context definition.

        runtime_context:
            Current runtime data scope.

        Returns
        -------
        object
            Resolved data.
        """
        raise NotImplementedError
