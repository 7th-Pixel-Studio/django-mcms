from abc import ABC, abstractmethod
from typing import Any


class DataRetriever(ABC):
    """Retrieves data from a registered data source."""

    @abstractmethod
    def retrieve(
        self,
        source: Any,
    ) -> Any:
        raise NotImplementedError
