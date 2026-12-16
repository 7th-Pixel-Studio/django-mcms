from dataclasses import dataclass
from enum import StrEnum
from typing import Any


class DataContextType(StrEnum):
    INTERNAL = "Internal"
    CONTEXT = "Context"
    JSON = "Json"


@dataclass(frozen=True, slots=True)
class DataContext:
    type: DataContextType
    source: str
    context: str
    query: dict[str, Any] | None = None

    def __eq__(self, other: "DataContext") -> bool:
        if other is None:
            return False

        if not isinstance(other, DataContext):
            return NotImplemented

        return (
            self.type == other.type
            and self.source == other.source
            and self.context == other.context
            and self.query == other.query
        )

    def serialize(self) -> dict[str, Any]:
        """
        Serialize the DataContext to a dictionary.

        Returns
        -------
        dict[str, Any]
            Serialized representation of the DataContext.
        """
        return {
            "type": self.type.value,
            "source": self.source,
            "context": self.context,
            "query": self.query,
        }

    def clone(self) -> "DataContext":
        """Return an independent copy (the query mapping is copied)."""
        return DataContext(
            type=self.type,
            source=self.source,
            context=self.context,
            query=self.query.copy() if self.query else None,
        )
