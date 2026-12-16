"""
Tests for data expressions.
"""

from dataclasses import dataclass

import pytest

from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.data.exceptions import DataExpressionError
from mcms.data.expressions.base import DataExpression


@dataclass
class Author:
    name: str


@dataclass
class Post:
    title: str
    author: Author


def test_parse_valid_expression():
    expression = DataExpression.parse(
        "--post.title--",
    )

    assert expression is not None
    assert expression.path == "post.title"


def test_parse_non_expression_returns_none():
    expression = DataExpression.parse(
        "post.title",
    )

    assert expression is None


def test_parse_empty_expression_returns_none():
    expression = DataExpression.parse(
        "----",
    )

    assert expression is None


def test_resolve_root_value():
    post = Post(
        title="Hello World",
        author=Author(name="Michael"),
    )

    context = RuntimeDataContext(
        values={"post": post},
    )

    expression = DataExpression(
        path="post",
    )

    assert expression.resolve(context) is post


def test_resolve_object_property():
    post = Post(
        title="Hello World",
        author=Author(name="Michael"),
    )

    context = RuntimeDataContext(
        values={"post": post},
    )

    expression = DataExpression(
        path="post.title",
    )

    assert expression.resolve(context) == "Hello World"


def test_resolve_nested_object_property():
    post = Post(
        title="Hello World",
        author=Author(name="Michael"),
    )

    context = RuntimeDataContext(
        values={"post": post},
    )

    expression = DataExpression(
        path="post.author.name",
    )

    assert expression.resolve(context) == "Michael"


def test_resolve_dictionary_value():
    context = RuntimeDataContext(
        values={
            "post": {
                "title": "Hello World",
            },
        },
    )

    expression = DataExpression(
        path="post.title",
    )

    assert expression.resolve(context) == "Hello World"


def test_resolve_missing_context_value_raises_key_error():
    context = RuntimeDataContext()

    expression = DataExpression(
        path="post.title",
    )

    with pytest.raises(DataExpressionError):
        expression.resolve(context)


def test_resolve_missing_property_raises_attribute_error():
    post = Post(
        title="Hello World",
        author=Author(name="Michael"),
    )

    context = RuntimeDataContext(
        values={"post": post},
    )

    expression = DataExpression(
        path="post.summary",
    )

    with pytest.raises(DataExpressionError):
        expression.resolve(context)


# --- Parsing (C1-C3, M3a) ---------------------------------------------------------


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("Hello --name--!", ["Hello ", DataExpression("name"), "!"]),  # C1, C2
        ("--a.b-- and --c--", [DataExpression("a.b"), " and ", DataExpression("c")]),
        ("--item--", DataExpression("item")),
        ("--!post.draft--", DataExpression("!post.draft")),
        ("--items.0.title--", DataExpression("items.0.title")),
    ],
)
def test_expressions_inside_text_are_found(value: str, expected: object) -> None:
    assert DataExpression.parse(value) == expected


@pytest.mark.parametrize(
    "value",
    ["a -- b -- c", "--", "----", "-- name --", "pre-- --post", "--1abc--", "x--y"],
)
def test_ordinary_text_is_not_an_expression(value: str) -> None:
    """Dashes in ordinary text were read as expressions before (C3)."""
    assert DataExpression.parse(value) is None


def test_list_positions_can_be_read() -> None:
    context = RuntimeDataContext({"items": [{"title": "First"}]})

    assert DataExpression("items.0.title").resolve(context) == "First"


def test_plain_objects_cannot_be_read() -> None:
    """Only mappings, lists and dataclasses: never arbitrary attributes (S5)."""

    class Model:
        password = "hash"

    context = RuntimeDataContext({"user": Model()})

    with pytest.raises(DataExpressionError):
        DataExpression("user.password").resolve(context)


def test_negation() -> None:
    context = RuntimeDataContext({"post": {"draft": False}})

    assert DataExpression("!post.draft").resolve(context) is True
