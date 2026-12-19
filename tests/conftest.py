"""Fixtures for every test."""

from __future__ import annotations

from collections.abc import Iterator

import pytest


@pytest.fixture(autouse=True)
def _empty_cache() -> Iterator[None]:
    """
    Start each test with an empty cache.

    The form submission limit counts in Django's cache, which otherwise
    lasts the whole test run and would refuse later tests' submissions.
    """
    try:
        from django.core.cache import cache
    except ImportError:  # tools that run the layer tests without Django
        yield
        return
    cache.clear()
    yield
