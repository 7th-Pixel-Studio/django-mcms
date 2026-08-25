from dataclasses import dataclass
from enum import StrEnum
from typing import Any


class DataContextType(StrEnum):
    INTERNAL = "Internal"
    CONTEXT = "Context"


@dataclass(frozen=True, slots=True)
class DataContext:
    type: DataContextType
    source: str
    context: str
    query: dict[str, Any] | None = None

    def __eq__(self, other: DataContextType) -> bool:
        return (
            self.type == other.type and
            self.source == other.source and
            self.context == other.context and
            self.query == other.query
        )