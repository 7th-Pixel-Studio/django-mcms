import pytest

from unittest.mock import Mock
from django.db import models

from mcms_data.contexts.base import DataContext, DataContextType
from mcms_data.contexts.runtime import RuntimeDataContext
from mcms_data.resolvers.resolver import DataResolver
from mcms_data.contexts.executor import DataContextExecutor


class PostModel(models.Model):
    title = models.CharField(
        max_length=255,
    )

    class Meta:
        app_label = "test_data_internal_resolver"


@pytest.mark.django_db
def test_executor_returns_empty_result_when_source_is_none():
    resolver = Mock(spec=DataResolver)

    resolver.resolve.return_value = None

    executor = DataContextExecutor(resolver)

    context = DataContext(
        type=DataContextType.INTERNAL,
        source="posts",
        context="post",
    )

    result = executor.execute(
        context,
        RuntimeDataContext(),
    )

    assert result.is_empty


@pytest.mark.django_db
def test_executor_creates_single_runtime_context():
    post = PostModel(
        title="Test PostModel",
    )

    resolver = Mock(spec=DataResolver)

    resolver.resolve.return_value = post

    executor = DataContextExecutor(resolver)

    context = DataContext(
        type=DataContextType.INTERNAL,
        source="posts",
        context="post",
    )

    result = executor.execute(
        context,
        RuntimeDataContext(),
    )

    assert result.is_single
    assert result.contexts[0].get("post") is post


def test_executor_creates_multiple_runtime_contexts():
    first = PostModel(title="First")
    second = PostModel(title="Second")

    resolver = Mock(spec=DataResolver)

    resolver.resolve.return_value = (
        first,
        second,
    )

    executor = DataContextExecutor(resolver)

    context = DataContext(
        type=DataContextType.INTERNAL,
        source="posts",
        context="post",
    )

    result = executor.execute(
        context,
        RuntimeDataContext(),
    )

    assert result.is_multiple

    assert result.contexts[0].get("post") is first
    assert result.contexts[1].get("post") is second


def test_executor_preserves_parent_context_for_nested_context():
    post = PostModel(
        title="Test Post",
    )

    author = object()

    parent_context = RuntimeDataContext(
        values={
            "post": post,
        },
    )

    resolver = Mock(spec=DataResolver)

    resolver.resolve.return_value = author

    executor = DataContextExecutor(resolver)

    context = DataContext(
        type=DataContextType.CONTEXT,
        source="--post.author--",
        context="author",
    )

    result = executor.execute(
        context,
        parent_context,
    )

    child_context = result.contexts[0]

    assert child_context.get("post") is post
    assert child_context.get("author") is author
