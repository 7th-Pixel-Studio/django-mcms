"""
Tests for data expressions.
"""

from dataclasses import dataclass

import pytest

from mcms_data.contexts.runtime import RuntimeDataContext
from mcms_data.expressions.base import DataExpression
from mcms_data.exceptions import DataExpressionError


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
