"""A page of results, and the details pages show in their page navigation."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Pagination:
    """Where a page sits: ``--page.page--`` of ``--page.pages--``."""

    page: int
    per_page: int
    total: int
    pages: int
    has_next: bool
    has_previous: bool


@dataclass(frozen=True, slots=True)
class PaginatedData:
    """One page: ``items`` and its ``pagination`` details."""

    items: Sequence[object]
    pagination: Pagination
