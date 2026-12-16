"""Data contexts: what data a node loads, and the name its subtree sees it by."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any


class DataContextType(StrEnum):
    """Where a data context's data comes from."""

    #: A registered database source (``source`` is its name).
    INTERNAL = "Internal"
    #: Data an ancestor loaded (``source`` is an expression, ``--data.items--``).
    CONTEXT = "Context"
    #: A JSON file among the static files (``source`` is its path).
    JSON = "Json"
    #: Site search results (``source`` is the search text, e.g. ``--query.q--``).
    #: Provided by :mod:`mcms.pages`.
    SEARCH = "Search"


@dataclass(frozen=True, slots=True)
class DataContext:
    """
    A node's data: load ``source`` (of ``type``), run ``query``, and name each
    result ``context`` for the node's subtree.
    """

    type: DataContextType
    source: str
    context: str
    query: dict[str, Any] | None = None

    def __eq__(self, other: object) -> bool:
        """Compare all four parts."""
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

    __hash__ = None  # type: ignore[assignment]  # the query dict is mutable

    def clone(self) -> DataContext:
        """Return an independent copy (the query mapping is copied)."""
        return DataContext(
            type=self.type,
            source=self.source,
            context=self.context,
            query=self.query.copy() if self.query else None,
        )
