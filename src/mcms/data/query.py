"""
The query a data context runs: filter, order, limit, paginate, or fetch one.

The editor stores the query as JSON on the node's data context::

    {
        "filter": [{"field": "category", "op": "eq", "value": "news"}],
        "order": ["-published_at"],
        "limit": 6,
        "pagination": {"key": "posts", "per_page": 12},
        "lookup": {"field": "slug", "value": "--url.slug--"},
        "required": true
    }

Every key is optional; ``{}`` returns the records in the source's default
order, up to its limit. Values may be data expressions (``--url.slug--``),
resolved against the page's data before the query runs. ``filter`` may also be
a plain object (``{"category": "news"}``), meaning "equals".

``lookup`` fetches a single record (or nothing): use it for a detail page.
``pagination`` reads the page number from the ``<key>_page`` URL parameter.
``"required": true`` makes the page answer 404 when the query finds nothing.

For database sources, fields must be in the source's allow-list. Values are
passed to the ORM as parameters, never as SQL.
"""

from __future__ import annotations

import operator
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from django.core.paginator import Paginator
from django.db import models

from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.data.exceptions import DataQueryError
from mcms.data.expressions.resolver import DataValueResolver
from mcms.data.pagination import PaginatedData, Pagination
from mcms.data.sources import DataSource

#: Filter operators and their ORM lookups.
OPERATORS: dict[str, str] = {
    "eq": "exact",
    "ne": "exact",  # applied with exclude()
    "contains": "contains",
    "icontains": "icontains",
    "in": "in",
    "gt": "gt",
    "gte": "gte",
    "lt": "lt",
    "lte": "lte",
    "isnull": "isnull",
}

_PYTHON_OPERATORS: dict[str, Callable[[Any, Any], bool]] = {
    "eq": operator.eq,
    "ne": operator.ne,
    "contains": lambda value, wanted: str(wanted) in str(value),
    "icontains": lambda value, wanted: str(wanted).lower() in str(value).lower(),
    "in": lambda value, wanted: value in wanted,
    "gt": operator.gt,
    "gte": operator.ge,
    "lt": operator.lt,
    "lte": operator.le,
    "isnull": lambda value, wanted: (value is None) == bool(wanted),
}

_KEYS = frozenset({"filter", "order", "limit", "pagination", "lookup", "required"})


def unknown_query_keys(data: Mapping[str, Any] | None) -> list[str]:
    """
    Return the keys of a query that MCMS's queries do not use, sorted.

    They are kept in the stored query (a project's own resolver may read
    them) and ignored by :meth:`Query.parse`.
    """
    if not isinstance(data, Mapping):
        return []
    return sorted(str(key) for key in set(data) - _KEYS)


_resolver = DataValueResolver()


@dataclass(frozen=True, slots=True)
class Condition:
    """One filter: ``field`` ``op`` ``value``."""

    field: str
    op: str
    value: object


@dataclass(frozen=True, slots=True)
class PageSpec:
    """Paginate by ``per_page``, reading the page from ``<key>_page``."""

    key: str
    per_page: int


def _positive_int(value: object, name: str) -> int:
    """Return ``value`` as a positive int (digit strings allowed)."""
    if isinstance(value, bool):
        raise DataQueryError(f"'{name}' must be a whole number.")
    if isinstance(value, str) and value.strip().isdigit():
        value = int(value.strip())
    if not isinstance(value, int) or value < 1:
        raise DataQueryError(f"'{name}' must be a whole number of at least 1.")
    return value


def _field_name(value: object, where: str) -> str:
    if not isinstance(value, str) or not value or value.startswith("_"):
        raise DataQueryError(f"{where} needs a field name.")
    return value


@dataclass(frozen=True, slots=True)
class Query:
    """A parsed, validated data context query. Build it with :meth:`parse`."""

    filters: tuple[Condition, ...] = ()
    order: tuple[str, ...] = ()
    limit: int | None = None
    pagination: PageSpec | None = None
    lookup: Condition | None = None

    @classmethod
    def parse(cls, data: Mapping[str, Any] | None) -> Query:
        """
        Parse the JSON form of a query.

        Raises
        ------
        DataQueryError
            If a part has the wrong shape.

        Keys MCMS does not use are ignored (:func:`unknown_query_keys`): they
        are for a project's own resolvers. The editor reports them.
        """
        if not data:
            return cls()
        if not isinstance(data, Mapping):
            raise DataQueryError("A query must be an object.")
        return cls(
            filters=cls._parse_filters(data.get("filter")),
            order=cls._parse_order(data.get("order")),
            limit=(
                _positive_int(data["limit"], "limit")
                if data.get("limit") is not None
                else None
            ),
            pagination=cls._parse_pagination(data.get("pagination")),
            lookup=cls._parse_lookup(data.get("lookup")),
        )

    @staticmethod
    def _parse_filters(value: object) -> tuple[Condition, ...]:
        if not value:
            return ()
        if isinstance(value, Mapping):
            return tuple(
                Condition(_field_name(name, "A filter"), "eq", wanted)
                for name, wanted in value.items()
            )
        if not isinstance(value, Sequence) or isinstance(value, str):
            raise DataQueryError("'filter' must be a list or an object.")
        conditions = []
        for item in value:
            if not isinstance(item, Mapping):
                raise DataQueryError("Each filter must be an object.")
            op = str(item.get("op", "eq"))
            if op not in OPERATORS:
                raise DataQueryError(
                    f"Unknown filter operator {op!r}; use one of {sorted(OPERATORS)}."
                )
            conditions.append(
                Condition(
                    _field_name(item.get("field"), "A filter"), op, item.get("value")
                )
            )
        return tuple(conditions)

    @staticmethod
    def _parse_order(value: object) -> tuple[str, ...]:
        if not value:
            return ()
        if isinstance(value, str):
            value = [value]
        if not isinstance(value, Sequence):
            raise DataQueryError("'order' must be a list of field names.")
        return tuple(
            _field_name(name, "'order'")
            if not str(name).startswith("-")
            else "-" + _field_name(str(name)[1:], "'order'")
            for name in value
        )

    @staticmethod
    def _parse_pagination(value: object) -> PageSpec | None:
        if not value:
            return None
        if not isinstance(value, Mapping):
            raise DataQueryError("'pagination' must be an object.")
        key = value.get("key") or "page"
        if (
            not isinstance(key, str)
            or not key.replace("_", "").replace("-", "").isalnum()
        ):
            raise DataQueryError(
                "The pagination key must be letters, digits, '-' or '_'."
            )
        return PageSpec(
            key=key, per_page=_positive_int(value.get("per_page", 12), "per_page")
        )

    @staticmethod
    def _parse_lookup(value: object) -> Condition | None:
        if not value:
            return None
        if not isinstance(value, Mapping) or "value" not in value:
            raise DataQueryError("'lookup' must be an object with 'field' and 'value'.")
        return Condition(
            _field_name(value.get("field", "pk"), "'lookup'"), "eq", value["value"]
        )

    # ------------------------------------------------------------------
    # Running
    # ------------------------------------------------------------------

    def run_on_source(self, source: DataSource, context: RuntimeDataContext) -> object:
        """
        Run the query on a database source.

        Returns a list of :class:`~mcms.data.sources.Record`, a
        :class:`PaginatedData` of them, or (with ``lookup``) one Record or
        ``None``.

        Raises
        ------
        DataQueryError
            If a field is not allowed or a value does not suit its field.
        """
        if source.depends_on_viewer:
            from mcms.core.access import note_viewer_used

            note_viewer_used()
        viewer = context.viewer
        records = source.records(viewer)
        try:
            for condition in self.filters:
                records = self._filter_queryset(source, records, condition, context)
            if self.lookup is not None:
                if self.lookup.field not in source.lookup_fields:
                    raise DataQueryError(
                        f"'{self.lookup.field}' cannot be used for a lookup on this source."
                    )
                wanted = _resolve(self.lookup.value, context)
                found = records.filter(
                    **{source.orm_name(self.lookup.field, viewer): wanted}
                ).first()
                return source.wrap(found, viewer) if found is not None else None
            ordering = self.order or source.ordering
            records = records.order_by(
                *(source.orm_name(name, viewer) for name in ordering)
            )
            if self.pagination is not None:
                per_page = min(self.pagination.per_page, source.max_limit)
                return _paginate(
                    records,
                    per_page,
                    self.pagination.key,
                    context,
                    wrap=lambda item: source.wrap(item, viewer),
                )
            limit = min(self.limit or source.max_limit, source.max_limit)
            return [source.wrap(item, viewer) for item in records[:limit]]
        except DataQueryError:
            raise
        except Exception as error:  # e.g. a ValidationError for a bad value
            raise DataQueryError(f"The query could not run: {error}") from error

    @staticmethod
    def _filter_queryset(
        source: DataSource,
        records: models.QuerySet[Any],
        condition: Condition,
        context: RuntimeDataContext,
    ) -> models.QuerySet[Any]:
        name = (
            f"{source.orm_name(condition.field, context.viewer)}"
            f"__{OPERATORS[condition.op]}"
        )
        wanted = _resolve(condition.value, context)
        if condition.op == "in" and not isinstance(wanted, (list, tuple)):
            raise DataQueryError("The 'in' operator needs a list of values.")
        if condition.op == "ne":
            return records.exclude(**{name: wanted})
        return records.filter(**{name: wanted})

    def run_on_items(self, items: object, context: RuntimeDataContext) -> object:
        """
        Run the query on in-memory data (a JSON file or a parent's data).

        Without filters, order, limit, pagination or lookup, ``items`` is
        returned unchanged. Otherwise ``items`` must be a list.
        """
        if self == Query():
            return items
        if not isinstance(items, (list, tuple)):
            raise DataQueryError("This query needs a list of items.")
        selected = list(items)
        try:
            for condition in self.filters:
                test = _PYTHON_OPERATORS[condition.op]
                wanted = _resolve(condition.value, context)
                selected = [
                    item
                    for item in selected
                    if test(_item_value(item, condition.field), wanted)
                ]
            if self.lookup is not None:
                wanted = _resolve(self.lookup.value, context)
                return next(
                    (
                        item
                        for item in selected
                        if _item_value(item, self.lookup.field) == wanted
                    ),
                    None,
                )
            for name in reversed(self.order):
                selected.sort(
                    key=_order_key(name.lstrip("-")), reverse=name.startswith("-")
                )
        except TypeError as error:
            raise DataQueryError(
                f"The query could not compare values: {error}"
            ) from error
        if self.pagination is not None:
            return _paginate(
                selected, self.pagination.per_page, self.pagination.key, context
            )
        if self.limit is not None:
            return selected[: self.limit]
        return selected


def _resolve(value: object, context: RuntimeDataContext) -> object:
    """Resolve data expressions in a query value (lists item by item)."""
    if isinstance(value, list):
        return [_resolver.resolve(item, context) for item in value]
    return _resolver.resolve(value, context)


def _item_value(item: object, field: str) -> object:
    """Return a (dotted) field of an in-memory item; ``None`` when missing."""
    value = item
    for part in field.split("."):
        if isinstance(value, Mapping):
            value = value.get(part)
        else:
            return None
    return value


def _order_key(field: str) -> Callable[[object], tuple[int, Any]]:
    """Return a sort key reading ``field`` from each item."""

    def key(item: object) -> tuple[int, Any]:
        return _sort_key(_item_value(item, field))

    return key


def _sort_key(value: object) -> tuple[int, Any]:
    """Sort ``None`` last and keep mixed numbers and text from colliding."""
    if value is None:
        return (2, "")
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return (0, value)
    return (1, str(value))


def _paginate(
    items: Any,
    per_page: int,
    key: str,
    context: RuntimeDataContext,
    *,
    wrap: Callable[[object], object] | None = None,
) -> PaginatedData:
    """Return one page of ``items``, the page number read from ``<key>_page``."""
    paginator = Paginator(items, per_page)
    page = paginator.get_page(context.get_page(key))
    objects = tuple(page.object_list)
    return PaginatedData(
        items=tuple(wrap(item) for item in objects) if wrap else objects,
        pagination=Pagination(
            page=page.number,
            per_page=per_page,
            total=paginator.count,
            pages=paginator.num_pages,
            has_next=page.has_next(),
            has_previous=page.has_previous(),
        ),
    )
