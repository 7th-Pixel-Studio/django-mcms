"""
Tests for runtime data contexts.
"""

import pytest

from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.data.exceptions import RuntimeContextError


def test_runtime_context_stores_and_retrieves_value():
    post = object()

    context = RuntimeDataContext(
        values={"post": post},
    )

    assert context.get("post") is post


def test_runtime_context_raises_key_error_for_missing_value():
    context = RuntimeDataContext()

    with pytest.raises(RuntimeContextError):
        context.get("post")


def test_child_context_retrieves_its_own_value():
    post = object()
    author = object()

    context = RuntimeDataContext(
        values={"post": post},
    )

    child = context.child(
        "author",
        author,
    )

    assert child.get("author") is author


def test_child_context_retrieves_parent_value():
    post = object()
    author = object()

    context = RuntimeDataContext(
        values={"post": post},
    )

    child = context.child(
        "author",
        author,
    )

    assert child.get("post") is post


def test_child_context_shadows_parent_value():
    parent_post = object()
    child_post = object()

    context = RuntimeDataContext(
        values={"post": parent_post},
    )

    child = context.child(
        "post",
        child_post,
    )

    assert child.get("post") is child_post
    assert context.get("post") is parent_post


def test_creating_child_does_not_mutate_parent():
    post = object()
    author = object()

    context = RuntimeDataContext(
        values={"post": post},
    )

    context.child(
        "author",
        author,
    )

    with pytest.raises(RuntimeContextError):
        context.get("author")
