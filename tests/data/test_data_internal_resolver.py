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


# --- Who may read (M10) ----------------------------------------------------------


@pytest.mark.django_db
def test_a_source_with_an_access_rule_is_empty_for_others(sites: None) -> None:
    from mcms.core.access import AccessRule, Audience, Viewer

    registry = _registry(access=AccessRule(Audience.SIGNED_IN))
    member = RuntimeDataContext(viewer=Viewer(signed_in=True))

    assert _names(_resolve(registry=registry)) == []
    assert (
        _resolve(
            {"lookup": {"field": "domain", "value": "alpha.example.com"}},
            registry=registry,
        )
        is None
    )
    assert _names(_resolve(registry=registry, context=member)) == [
        "Alpha",
        "Bravo",
        "Charlie",
    ]


@pytest.mark.django_db
def test_a_source_narrows_records_per_viewer(sites: None) -> None:
    from mcms.core.access import Viewer

    registry = _registry(
        for_viewer=lambda records, viewer: records.filter(
            name__in=viewer.groups or {"Alpha"}
        )
    )
    member = RuntimeDataContext(
        viewer=Viewer(signed_in=True, groups=frozenset({"Bravo"}))
    )

    assert _names(_resolve(registry=registry)) == ["Alpha"]
    assert _names(_resolve(registry=registry, context=member)) == ["Bravo"]


# --- Field rules (M10) ------------------------------------------------------------


def _members_name(**options: Any) -> DataRegistry:
    from mcms.core.access import AccessRule, Audience

    return _registry(
        ordering=["domain"],
        field_access={"name": AccessRule(Audience.SIGNED_IN)},
        **options,
    )


def test_field_rules_must_name_allowed_fields_not_lookups_or_ordering() -> None:
    from mcms.core.access import AccessRule, Audience

    rule = AccessRule(Audience.SIGNED_IN)
    with pytest.raises(UnsupportedDataModelError, match="not in fields"):
        _registry(ordering=["domain"], field_access={"secret": rule})
    with pytest.raises(UnsupportedDataModelError, match="lookup"):
        _registry(ordering=["name"], field_access={"domain": rule})
    with pytest.raises(UnsupportedDataModelError, match="ordering"):
        _registry(lookup_fields=[], field_access={"name": rule})


def test_restricted_fields_are_marked_for_the_editor() -> None:
    described = _members_name().describe()

    assert described["sites"]["name"]["restricted"] is True
    assert "restricted" not in described["sites"]["domain"]


def test_a_hidden_field_reads_as_empty() -> None:
    from types import SimpleNamespace

    record = Record(
        SimpleNamespace(name="Alpha", domain="a.example"), {"name", "domain"}, {"name"}
    )

    assert record["name"] is None
    assert record["domain"] == "a.example"
    assert list(record) == ["domain", "name"]


@pytest.mark.django_db
def test_field_rules_per_viewer(sites: None) -> None:
    from mcms.core.access import Viewer

    registry = _members_name()
    member = RuntimeDataContext(viewer=Viewer(signed_in=True))

    guest_records = _resolve(registry=registry)
    member_records = _resolve(registry=registry, context=member)

    assert [record["name"] for record in guest_records] == [None, None, None]
    assert [record["domain"] for record in guest_records][0] == "alpha.example.com"
    assert sorted(record["name"] for record in member_records) == [
        "Alpha",
        "Bravo",
        "Charlie",
    ]


@pytest.mark.django_db
def test_a_hidden_field_cannot_be_filtered_or_ordered_by(sites: None) -> None:
    from mcms.core.access import Viewer

    registry = _members_name()
    member = RuntimeDataContext(viewer=Viewer(signed_in=True))

    with pytest.raises(DataQueryError, match="may not read"):
        _resolve({"filter": {"name": "Bravo"}}, registry=registry)
    with pytest.raises(DataQueryError, match="may not read"):
        _resolve({"order": ["name"]}, registry=registry)
    assert _names(
        _resolve({"filter": {"name": "Bravo"}}, registry=registry, context=member)
    ) == ["Bravo"]
