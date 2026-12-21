"""
A JSON field that keeps the order of keys on every database (known issue O7).

Postgres stores ``JSONField`` values as ``jsonb``, which sorts the keys of
every object (shortest first, then by bytes). SQLite and the other databases
keep the order they were given. MCMS relies on that order in a few places: a
theme's styles become CSS rules in that order, and two rules of equal weight
that set the same property resolve to the later one.

:class:`OrderedJSONField` stores its value in a form that only uses arrays for
order, which every database keeps::

    {"mcms_ordered_json": 1, "value": {"o": [["header", {...}], ["footer", {...}]]}}

Inside ``value`` every object is written as ``{"o": [[key, value], ...]}``;
arrays and plain values are unchanged. Reading turns it back into ordinary
dicts, in the original order. A value stored before the field was used (a
plain JSON value) is read as it is, so no data migration is needed; it is
written in the new form the next time it is saved.

The stored form is an internal detail: always read the field through the
model. JSON lookups (``styles__header``) do not work on these fields.
"""

from __future__ import annotations

from typing import Any

from django.db import models

#: Marks a value written by :class:`OrderedJSONField`.
MARKER = "mcms_ordered_json"

#: Version of the stored form.
FORMAT = 1

#: The key of an encoded object's ``[key, value]`` pairs.
PAIRS = "o"


def encode(value: Any) -> Any:
    """Return ``value`` with every dict written as its ``[key, value]`` pairs."""
    if isinstance(value, dict):
        return {PAIRS: [[key, encode(item)] for key, item in value.items()]}
    if isinstance(value, (list, tuple)):
        return [encode(item) for item in value]
    return value


def decode(value: Any) -> Any:
    """Undo :func:`encode`."""
    if isinstance(value, dict):
        return {key: decode(item) for key, item in value.get(PAIRS, [])}
    if isinstance(value, list):
        return [decode(item) for item in value]
    return value


def wrap(value: Any) -> Any:
    """Return the stored form of ``value`` (``None`` stays ``None``)."""
    if value is None:
        return None
    return {MARKER: FORMAT, "value": encode(value)}


def is_wrapped(value: Any) -> bool:
    """Whether ``value`` is in the stored form."""
    return (
        isinstance(value, dict)
        and set(value) == {MARKER, "value"}
        and value[MARKER] == FORMAT
    )


def unwrap(value: Any) -> Any:
    """Return the value stored as ``value``; a plain (older) value is returned as is."""
    if is_wrapped(value):
        return decode(value["value"])
    return value


class OrderedJSONField(models.JSONField):
    """A ``JSONField`` whose objects keep the order of their keys on every database."""

    def get_prep_value(self, value: Any) -> Any:
        """Write ``value`` in the stored form (expressions are left alone)."""
        value = super().get_prep_value(value)
        if hasattr(value, "resolve_expression"):
            return value
        return wrap(value)

    def from_db_value(self, value: Any, expression: Any, connection: Any) -> Any:
        """Read the stored form back into ordinary, ordered dicts."""
        return unwrap(super().from_db_value(value, expression, connection))
