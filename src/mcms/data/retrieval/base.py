from abc import ABC, abstractmethod
from typing import Any

from mcms.data.contexts.runtime import RuntimeDataContext


class DataRetriever(ABC):
    """Retrieves data from a registered data source."""

    @abstractmethod
    def retrieve(
        self,
        source: Any,
        query: dict[Any, Any] | None,
        runtime_context: RuntimeDataContext,
    ) -> Any:
        raise NotImplementedError
