from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Pagination:
    page: int
    per_page: int
    total: int
    pages: int
    has_next: bool
    has_previous: bool


@dataclass(frozen=True, slots=True)
class PaginatedData:
    items: Sequence[object]
    pagination: Pagination
