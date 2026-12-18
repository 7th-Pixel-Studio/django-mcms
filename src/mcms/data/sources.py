"""
Data sources: the database models pages may read, and which of their fields.

A developer registers each model a page may show, with an explicit list of
readable fields (the *allow-list*)::

    data_registry.register(
        "posts",
        Post,
        fields=["title", "slug", "summary", "published_at", "author.name"],
        lookup_fields=["slug"],
        queryset=lambda: Post.objects.filter(published=True),
        ordering=["-published_at"],
    )

Pages see records only through :class:`Record`, which exposes the allowed
fields and nothing else: not other columns (a password hash, an email
address), not methods, not Python internals. Filters and ordering may only use
allowed fields too. Dotted names (``author.name``) allow a field of a related
object.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from django.db import models

from mcms.data.exceptions import DataExpressionError, UnsupportedDataModelError

#: Most records one query may return when it sets no limit or a larger one.
DEFAULT_MAX_LIMIT = 100


def _normalise_fields(fields: Iterable[str]) -> frozenset[str]:
    """Return the allow-list, checking each name."""
    names = frozenset(str(name).strip() for name in fields)
    for name in names:
        parts = name.split(".")
        if not name or any(not part or part.startswith("_") for part in parts):
            raise UnsupportedDataModelError(
                f"Field {name!r} is not a valid field name "
                "(empty parts and names starting with '_' are not allowed)."
            )
    return names


@dataclass(frozen=True)
class DataSource:
    """
    A model that pages may read, with the fields they may use.

    Attributes
    ----------
    model:
        The Django model.
    fields:
        Readable fields. ``pk`` is always readable. Dotted names reach fields of
        related objects (``author.name``).
    lookup_fields:
        Fields a page may use to fetch one record (``{"lookup": ...}``), such as
        ``slug``. Must be among ``fields`` (``pk`` is always allowed).
    queryset:
        Returns the records pages may see, e.g. only published ones. Defaults
        to all records.
    ordering:
        Order used when a query gives none (``-`` for descending).
    max_limit:
        Most records one query may return.
    label:
        Name shown in the editor.
    """

    model: type[models.Model]
    fields: frozenset[str]
    lookup_fields: frozenset[str] = frozenset({"pk"})
    queryset: Callable[[], models.QuerySet[Any]] | None = None
    ordering: tuple[str, ...] = ("-pk",)
    max_limit: int = DEFAULT_MAX_LIMIT
    label: str = ""
    readable: frozenset[str] = field(init=False)

    def __post_init__(self) -> None:
        if not (isinstance(self.model, type) and issubclass(self.model, models.Model)):
            raise UnsupportedDataModelError(f"{self.model!r} is not a Model subclass.")
        object.__setattr__(self, "fields", _normalise_fields(self.fields))
        object.__setattr__(self, "readable", self.fields | {"pk"})
        lookups = _normalise_fields(self.lookup_fields) | {"pk"}
        unknown = lookups - self.readable
        if unknown:
            raise UnsupportedDataModelError(
                f"Lookup fields {sorted(unknown)} must also be in fields."
            )
        object.__setattr__(self, "lookup_fields", lookups)
        for name in self.ordering:
            if name.lstrip("-") not in self.readable:
                raise UnsupportedDataModelError(
                    f"Ordering field {name!r} must be in fields."
                )
        if self.max_limit < 1:
            raise UnsupportedDataModelError("max_limit must be at least 1.")

    @classmethod
    def create(
        cls,
        model: type[models.Model],
        *,
        fields: Iterable[str],
        lookup_fields: Iterable[str] = (),
        queryset: Callable[[], models.QuerySet[Any]] | None = None,
        ordering: Sequence[str] = ("-pk",),
        max_limit: int = DEFAULT_MAX_LIMIT,
        label: str = "",
    ) -> DataSource:
        """Build a source from plain iterables (what ``register`` accepts)."""
        return cls(
            model=model,
            fields=frozenset(fields),
            lookup_fields=frozenset(lookup_fields) | {"pk"},
            queryset=queryset,
            ordering=tuple(ordering),
            max_limit=max_limit,
            label=label or str(model._meta.verbose_name_plural),
        )

    def records(self) -> models.QuerySet[Any]:
        """Return the records pages may see (unordered, unfiltered)."""
        if self.queryset is not None:
            return self.queryset()
        return self.model._default_manager.all()

    def orm_name(self, name: str) -> str:
        """Return the ORM lookup for an allowed field (``author.name`` → ``author__name``)."""
        if name.lstrip("-") not in self.readable:
            raise DataExpressionError(f"Field {name!r} is not readable on this source.")
        return name.replace(".", "__")

    def wrap(self, instance: object) -> Record:
        """Return ``instance`` as a :class:`Record` showing the allowed fields."""
        return Record(instance, self.readable)

    def describe(self) -> dict[str, dict[str, Any]]:
        """
        Describe the allowed fields for the editor's data panel.

        Each field has its Django ``type`` and whether a query may ``lookup``
        a record by it.
        """
        described: dict[str, dict[str, Any]] = {}
        for name in sorted(self.readable):
            described[name] = {
                "type": self._field_type(name),
                "lookup": name in self.lookup_fields,
            }
        return described

    def _field_type(self, name: str) -> str:
        """Return the Django field type of an allowed (possibly dotted) field."""
        model: Any = self.model
        parts = name.split(".")
        for index, part in enumerate(parts):
            if part == "pk":
                return str(model._meta.pk.get_internal_type())
            try:
                model_field = model._meta.get_field(part)
            except Exception:
                return "Unknown"
            if index == len(parts) - 1:
                return str(model_field.get_internal_type())
            model = model_field.related_model
            if model is None:
                return "Unknown"
        return "Unknown"


class Record(Mapping[str, Any]):
    """
    A read-only view of an object that shows only allowed fields.

    ``record["title"]`` returns the value; a field whose allow-list continues
    (``author`` when ``author.name`` is allowed) returns another Record. Any
    other name raises :class:`~mcms.data.exceptions.DataExpressionError`.
    """

    __slots__ = ("_allowed", "_instance")

    def __init__(self, instance: object, allowed: Iterable[str]) -> None:
        self._instance = instance
        self._allowed = frozenset(allowed)

    def _direct(self) -> set[str]:
        return {name.split(".", 1)[0] for name in self._allowed}

    def __getitem__(self, name: str) -> Any:
        if name not in self._direct():
            raise DataExpressionError(f"'{name}' is not a readable field.")
        value = getattr(self._instance, name, None)
        nested = {
            rest
            for allowed in self._allowed
            for head, _, rest in [allowed.partition(".")]
            if head == name and rest
        }
        if isinstance(value, models.Manager):
            # A to-many relation: only its allowed fields, item by item.
            return [Record(item, nested) for item in value.all()] if nested else []
        if nested and value is not None:
            return Record(value, nested)
        return value

    def __iter__(self) -> Any:
        return iter(sorted(self._direct()))

    def __len__(self) -> int:
        return len(self._direct())

    def __str__(self) -> str:
        return str(self._instance)

    def __repr__(self) -> str:
        return f"Record({self._instance!r}, fields={sorted(self._allowed)})"

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Record):
            return self._instance == other._instance and self._allowed == other._allowed
        return NotImplemented

    def __hash__(self) -> int:
        return hash((id(self._instance), self._allowed))
