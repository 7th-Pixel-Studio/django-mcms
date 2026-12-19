"""
Query parsing, and queries on in-memory data (JSON files, parents' data) (M3a).
"""

from __future__ import annotations

from typing import Any

import pytest
from django.test import RequestFactory

from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.data.exceptions import DataQueryError
from mcms.data.pagination import PaginatedData
from mcms.data.query import Condition, PageSpec, Query, unknown_query_keys

ITEMS: list[dict[str, Any]] = [
    {"title": "Charlie", "year": 2021, "tag": "web"},
    {"title": "Alpha", "year": 2023, "tag": "print"},
    {"title": "Bravo", "year": 2022, "tag": "web"},
]


def _run(query: dict[str, Any], context: RuntimeDataContext | None = None) -> Any:
    return Query.parse(query).run_on_items(ITEMS, context or RuntimeDataContext())


def _titles(result: Any) -> list[str]:
    return [item["title"] for item in result]


# --- Parsing ----------------------------------------------------------------------


def test_empty_queries() -> None:
    assert Query.parse(None) == Query()
    assert Query.parse({}) == Query()


def test_full_query_parses() -> None:
    query = Query.parse(
        {
            "filter": [{"field": "tag", "op": "eq", "value": "web"}],
            "order": "-year",
            "limit": "5",
            "pagination": {"key": "projects", "per_page": "3"},
            "lookup": {"field": "slug", "value": "--url.slug--"},
        }
    )

    assert query.filters == (Condition("tag", "eq", "web"),)
    assert query.order == ("-year",)
    assert query.limit == 5
    assert query.pagination == PageSpec("projects", 3)
    assert query.lookup == Condition("slug", "eq", "--url.slug--")


@pytest.mark.parametrize(
    "data",
    [
        {"filter": [{"field": "tag", "op": "like", "value": "x"}]},
        {"filter": [{"field": "_secret", "value": "x"}]},
        {"filter": "tag=web"},
        {"limit": 0},
        {"limit": True},
        {"pagination": {"key": "a b"}},
        {"lookup": {"field": "slug"}},
        {"order": ["-__class__"]},
    ],
)
def test_malformed_queries_are_rejected(data: dict[str, Any]) -> None:
    with pytest.raises(DataQueryError):
        Query.parse(data)


def test_keys_mcms_does_not_use_are_ignored_and_listed() -> None:
    data = {"limit": 2, "where": {}, "note": "for my resolver"}

    assert Query.parse(data).limit == 2
    assert unknown_query_keys(data) == ["note", "where"]
    assert unknown_query_keys(None) == []


# --- In-memory data --------------------------------------------------------------------


def test_an_empty_query_returns_the_data_unchanged() -> None:
    data = {"not": "a list"}

    assert Query().run_on_items(data, RuntimeDataContext()) is data


def test_filter_order_and_limit() -> None:
    assert _titles(_run({"filter": {"tag": "web"}})) == ["Charlie", "Bravo"]
    assert _titles(_run({"order": ["title"]})) == ["Alpha", "Bravo", "Charlie"]
    assert _titles(_run({"order": ["-year"], "limit": 2})) == ["Alpha", "Bravo"]
    assert _titles(
        _run({"filter": [{"field": "year", "op": "gte", "value": 2022}]})
    ) == [
        "Alpha",
        "Bravo",
    ]


def test_lookup_finds_one_item() -> None:
    context = RuntimeDataContext({"wanted": "Bravo"})

    found = _run({"lookup": {"field": "title", "value": "--wanted--"}}, context)

    assert found == ITEMS[2]
    assert _run({"lookup": {"field": "title", "value": "Nope"}}) is None


def test_pagination_of_items() -> None:
    context = RuntimeDataContext(
        request=RequestFactory().get("/", {"projects_page": "2"})
    )

    result = _run({"pagination": {"key": "projects", "per_page": 2}}, context)

    assert isinstance(result, PaginatedData)
    assert _titles(result.items) == ["Bravo"]
    assert result.pagination.has_previous


def test_a_query_on_something_other_than_a_list_is_an_error() -> None:
    with pytest.raises(DataQueryError):
        Query.parse({"limit": 1}).run_on_items({"a": 1}, RuntimeDataContext())


def test_order_with_missing_values_puts_them_last() -> None:
    items = [{"n": None}, {"n": 2}, {"n": 1}]

    result = Query.parse({"order": ["n"]}).run_on_items(items, RuntimeDataContext())

    assert [item["n"] for item in result] == [1, 2, None]
