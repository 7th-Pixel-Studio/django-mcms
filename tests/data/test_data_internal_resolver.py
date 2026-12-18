"""
Database data sources (M3a).

Uses ``django.contrib.sites``' ``Site`` (fields ``domain`` and ``name``) as the
model, so the tests need no models of their own.

* A source needs an allow-list; pages see only allowed fields.
* Queries filter, order, limit, paginate and look up one record, using only
  allowed fields; values may be data expressions.
"""

from __future__ import annotations

from typing import Any

import pytest
from django.contrib.sites.models import Site
from django.test import RequestFactory

from mcms.data.contexts.base import DataContext, DataContextType
from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.data.exceptions import (
    DataExpressionError,
    DataQueryError,
    UnsupportedDataModelError,
)
from mcms.data.expressions.base import DataExpression
from mcms.data.pagination import PaginatedData
from mcms.data.registry import DataRegistry
from mcms.data.resolvers.internal import InternalDataSourceResolver
from mcms.data.sources import Record


def _registry(**options: Any) -> DataRegistry:
    registry = DataRegistry()
    registry.register(
        "sites",
        Site,
        fields=options.pop("fields", ["name", "domain"]),
        lookup_fields=options.pop("lookup_fields", ["domain"]),
        ordering=options.pop("ordering", ["name"]),
        **options,
    )
    return registry


def _resolve(
    query: dict[str, Any] | None = None,
    *,
    registry: DataRegistry | None = None,
    context: RuntimeDataContext | None = None,
) -> Any:
    resolver = InternalDataSourceResolver(registry or _registry())
    return resolver.resolve(
        DataContext(DataContextType.INTERNAL, "sites", "site", query),
        context or RuntimeDataContext(),
    )


@pytest.fixture
def sites(db: None) -> None:
    Site.objects.all().delete()
    for name in ("Charlie", "Alpha", "Bravo"):
        Site.objects.create(domain=f"{name.lower()}.example.com", name=name)


# --- Registration -------------------------------------------------------------


def test_a_model_needs_a_field_list() -> None:
    with pytest.raises(UnsupportedDataModelError, match="fields"):
        DataRegistry().register("sites", Site)


def test_private_field_names_are_refused() -> None:
    with pytest.raises(UnsupportedDataModelError):
        _registry(fields=["name", "_state"])


def test_lookup_and_ordering_fields_must_be_allowed() -> None:
    with pytest.raises(UnsupportedDataModelError):
        _registry(lookup_fields=["id"], fields=["name"])
    with pytest.raises(UnsupportedDataModelError):
        _registry(ordering=["domain"], fields=["name"])


def test_describe_lists_only_allowed_fields() -> None:
    described = _registry(fields=["name"], lookup_fields=[]).describe()

    assert set(described["sites"]) == {"name", "pk"}
    assert described["sites"]["name"]["type"] == "CharField"


def test_describe_says_which_fields_allow_a_lookup() -> None:
    described = _registry(
        fields=["name", "domain"], lookup_fields=["domain"]
    ).describe()

    assert described["sites"]["domain"]["lookup"] is True
    assert described["sites"]["pk"]["lookup"] is True
    assert described["sites"]["name"]["lookup"] is False


# --- Records -------------------------------------------------------------------------


@pytest.mark.django_db
def test_records_show_only_allowed_fields(sites: None) -> None:
    (record, *_rest) = _resolve(registry=_registry(fields=["name"], lookup_fields=[]))

    assert isinstance(record, Record)
    assert record["name"] == "Alpha"
    context = RuntimeDataContext({"site": record})
    with pytest.raises(DataExpressionError):
        DataExpression("site.domain").resolve(context)
    with pytest.raises(DataExpressionError):
        DataExpression("site.save").resolve(context)


# --- Queries -------------------------------------------------------------------------


def _names(result: Any) -> list[str]:
    return [record["name"] for record in result]


@pytest.mark.django_db
def test_default_order_and_limit(sites: None) -> None:
    assert _names(_resolve()) == ["Alpha", "Bravo", "Charlie"]
    assert _names(_resolve(registry=_registry(max_limit=2))) == ["Alpha", "Bravo"]


@pytest.mark.django_db
def test_order_and_limit(sites: None) -> None:
    assert _names(_resolve({"order": ["-name"], "limit": 2})) == ["Charlie", "Bravo"]


@pytest.mark.django_db
def test_filters(sites: None) -> None:
    assert _names(_resolve({"filter": {"name": "Bravo"}})) == ["Bravo"]
    assert _names(
        _resolve({"filter": [{"field": "name", "op": "ne", "value": "Bravo"}]})
    ) == ["Alpha", "Charlie"]
    assert _names(
        _resolve({"filter": [{"field": "domain", "op": "icontains", "value": "ALPHA"}]})
    ) == ["Alpha"]
    assert _names(
        _resolve(
            {"filter": [{"field": "name", "op": "in", "value": ["Alpha", "Charlie"]}]}
        )
    ) == ["Alpha", "Charlie"]


@pytest.mark.django_db
def test_filter_values_can_be_expressions(sites: None) -> None:
    context = RuntimeDataContext({"wanted": {"name": "Charlie"}})

    result = _resolve({"filter": {"name": "--wanted.name--"}}, context=context)

    assert _names(result) == ["Charlie"]


@pytest.mark.django_db
def test_fields_outside_the_allow_list_are_refused(sites: None) -> None:
    registry = _registry(fields=["name"], lookup_fields=[])
    with pytest.raises(DataQueryError):
        _resolve({"filter": {"domain": "x"}}, registry=registry)
    with pytest.raises(DataQueryError):
        _resolve({"order": ["domain"]}, registry=registry)


@pytest.mark.django_db
def test_lookup_returns_one_record_or_none(sites: None) -> None:
    found = _resolve({"lookup": {"field": "domain", "value": "bravo.example.com"}})
    missing = _resolve({"lookup": {"field": "domain", "value": "nope"}})

    assert found["name"] == "Bravo"
    assert missing is None


@pytest.mark.django_db
def test_lookup_needs_a_lookup_field(sites: None) -> None:
    with pytest.raises(DataQueryError, match="lookup"):
        _resolve({"lookup": {"field": "name", "value": "Bravo"}})


@pytest.mark.django_db
def test_pagination_reads_the_key_page_parameter(sites: None) -> None:
    """Before M3a the page number was read from ``<key>_page_page`` (C5)."""
    context = RuntimeDataContext(request=RequestFactory().get("/", {"sites_page": "2"}))

    result = _resolve(
        {"pagination": {"key": "sites", "per_page": "2"}}, context=context
    )

    assert isinstance(result, PaginatedData)
    assert _names(result.items) == ["Charlie"]
    assert result.pagination.page == 2
    assert result.pagination.pages == 2


@pytest.mark.django_db
def test_a_bad_page_number_gives_page_one(sites: None) -> None:
    """``get_page`` used to return the error instead of raising it (C8)."""
    context = RuntimeDataContext(request=RequestFactory().get("/", {"sites_page": "x"}))

    result = _resolve({"pagination": {"key": "sites", "per_page": 2}}, context=context)

    assert result.pagination.page == 1


@pytest.mark.django_db
def test_custom_querysets_limit_what_pages_see(sites: None) -> None:
    registry = _registry(queryset=lambda: Site.objects.exclude(name="Alpha"))

    assert _names(_resolve(registry=registry)) == ["Bravo", "Charlie"]
