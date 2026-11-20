"""
Tests for data context results.
"""

import pytest

from django.db import models

from mcms_data.contexts.result import DataContextResult
from mcms_data.contexts.runtime import RuntimeDataContext


class Post(models.Model):
    title = models.CharField(
        max_length=255,
    )

    class Meta:
        app_label = "test_data_internal_resolver"


def test_empty_result_contains_no_contexts():
    result = DataContextResult.empty()

    assert result.contexts == ()
    assert result.is_empty
    assert not result.is_single
    assert not result.is_multiple


def test_single_result_contains_one_context():
    post = Post(
        title="Test Post",
    )

    context = RuntimeDataContext(
        values={"post": post},
    )

    result = DataContextResult.single(
        context,
    )

    assert result.contexts == (context,)
    assert not result.is_empty
    assert result.is_single
    assert not result.is_multiple


def test_multiple_result_contains_multiple_contexts():
    first_post = Post(
        title="First Post",
    )

    second_post = Post(
        title="Second Post",
    )

    first = RuntimeDataContext(
        values={"post": first_post},
    )

    second = RuntimeDataContext(
        values={"post": second_post},
    )

    result = DataContextResult.multiple(
        (first, second),
    )

    assert result.contexts == (
        first,
        second,
    )

    assert not result.is_empty
    assert not result.is_single
    assert result.is_multiple


def test_result_is_immutable():
    result = DataContextResult.single(
        RuntimeDataContext(),
    )

    with pytest.raises(AttributeError):
        result.contexts = ()
