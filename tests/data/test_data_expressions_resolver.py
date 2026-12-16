"""
Tests for data value resolution.
"""

from dataclasses import dataclass

from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.data.expressions.resolver import DataValueResolver


@dataclass
class Author:
    name: str


@dataclass
class Post:
    title: str
    author: Author


def test_resolver_returns_static_string_unchanged():
    resolver = DataValueResolver()

    context = RuntimeDataContext()

    result = resolver.resolve(
        "Hello world",
        context,
    )

    assert result == "Hello world"


def test_resolver_returns_non_string_value_unchanged():
    resolver = DataValueResolver()

    context = RuntimeDataContext()

    value = 42

    result = resolver.resolve(
        value,
        context,
    )

    assert result == 42


def test_resolver_resolves_data_expression():
    resolver = DataValueResolver()

    post = Post(
        title="Hello World",
        author=Author(
            name="Michael",
        ),
    )

    context = RuntimeDataContext(
        values={
            "post": post,
        },
    )

    result = resolver.resolve(
        "--post.title--",
        context,
    )

    assert result == "Hello World"


def test_resolver_resolves_nested_expression():
    resolver = DataValueResolver()

    post = Post(
        title="Hello World",
        author=Author(
            name="Michael",
        ),
    )

    context = RuntimeDataContext(
        values={
            "post": post,
        },
    )

    result = resolver.resolve(
        "--post.author.name--",
        context,
    )

    assert result == "Michael"


def test_resolver_returns_invalid_expression_unchanged():
    resolver = DataValueResolver()

    context = RuntimeDataContext()

    result = resolver.resolve(
        "--",
        context,
    )

    assert result == "--"


def test_resolver_interpolates_expressions_in_text():
    """Text around an expression is kept and the value inserted (C1)."""
    resolver = DataValueResolver()

    context = RuntimeDataContext(
        values={
            "post": Post(
                title="Hello World",
                author=Author(name="Michael"),
            ),
        },
    )

    result = resolver.resolve(
        "Post: --post.title--",
        context,
    )

    assert result == "Post: Hello World"
