"""
OrderedJSONField keeps the order of keys on every database (known issue O7).

Postgres ``jsonb`` sorts object keys; the stored form uses arrays for order,
which every database keeps. The database tests run on SQLite and, in CI, on
Postgres, where they are the real check.
"""

from __future__ import annotations

import json
from typing import Any

import pytest
from django.contrib.sites.models import Site

from mcms.core.models.fields import MARKER, decode, encode, unwrap, wrap
from mcms.design.models.theme import ThemeModel
from mcms.pages.models.forms import FormSubmissionModel


def _like_jsonb(value: Any) -> Any:
    """Reorder every object's keys as Postgres jsonb does: shortest, then by bytes."""
    if isinstance(value, dict):
        keys = sorted(value, key=lambda key: (len(key.encode()), key.encode()))
        return {key: _like_jsonb(value[key]) for key in keys}
    if isinstance(value, list):
        return [_like_jsonb(item) for item in value]
    return value


VALUE: dict[str, Any] = {
    "header": {"padding": "1rem", "border": "0", "border-bottom": "1px solid"},
    "body": {"states": {"hover": {"color": "red"}, "focus": {}}},
    "a": [{"z": 1, "y": 2}, "text", 3, None, True],
    "empty": {},
}


def test_the_order_survives_a_database_that_sorts_keys() -> None:
    stored = json.loads(json.dumps(wrap(VALUE)))

    read = unwrap(_like_jsonb(stored))

    assert read == VALUE
    assert list(read) == ["header", "body", "a", "empty"]
    assert list(read["header"]) == ["padding", "border", "border-bottom"]
    assert list(read["body"]["states"]) == ["hover", "focus"]
    assert list(read["a"][0]) == ["z", "y"]


def test_values_stored_before_are_read_as_they_are() -> None:
    assert unwrap({"header": {"color": "red"}}) == {"header": {"color": "red"}}
    assert unwrap([1, 2]) == [1, 2]
    assert unwrap("text") == "text"
    assert unwrap(None) is None


def test_a_value_shaped_like_the_marker_is_kept() -> None:
    # Only an exact {marker, value} object of the known format is unwrapped.
    assert unwrap({MARKER: 1, "value": {}, "other": 1}) == {
        MARKER: 1,
        "value": {},
        "other": 1,
    }
    assert wrap(None) is None
    assert unwrap(wrap({MARKER: 1, "value": 2})) == {MARKER: 1, "value": 2}


def test_encode_and_decode_are_opposites() -> None:
    assert decode(encode(VALUE)) == VALUE
    assert decode(encode([{"b": 1, "a": 2}])) == [{"b": 1, "a": 2}]
    assert encode(("x", {"k": 1})) == ["x", {"o": [["k", 1]]}]


@pytest.mark.django_db
def test_a_stored_theme_keeps_the_order_of_its_styles() -> None:
    styles = {
        "section": {"properties": {"padding": "2rem"}},
        "card": {"properties": {"border": "0", "border-color": "red"}},
        "a": {"properties": {}},
    }
    theme = ThemeModel.objects.create(
        identifier="ordered",
        name="Ordered",
        description="",
        version="1.0.0",
        author="",
        breakpoints={"md": 768, "sm": 480},
        tokens={},
        styles=styles,
        metadata={},
    )

    theme.refresh_from_db()

    assert list(theme.styles) == ["section", "card", "a"]
    assert list(theme.styles["card"]["properties"]) == ["border", "border-color"]
    assert list(theme.breakpoints) == ["md", "sm"]
    assert theme.effects is None
    assert list(ThemeModel.objects.values_list("styles", flat=True).get()) == [
        "section",
        "card",
        "a",
    ]


@pytest.mark.django_db
def test_a_form_submission_keeps_the_order_of_its_fields() -> None:
    data = {"name": "Ada", "message": "Hello", "email": "ada@example.com"}
    submission = FormSubmissionModel.objects.create(
        site=Site.objects.get_current(), form="contact", data=data
    )

    submission.refresh_from_db()

    assert list(submission.data) == ["name", "message", "email"]
