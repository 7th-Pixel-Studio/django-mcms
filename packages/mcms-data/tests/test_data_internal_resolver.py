import pytest

from django.db import models

from mcms_data.contexts.base import DataContext, DataContextType
from mcms_data.contexts.runtime import RuntimeDataContext
from mcms_data.resolvers.internal import InternalDataSourceResolver
from mcms_data.registry import DataRegistry

class Post(models.Model):
    title = models.CharField(max_length=255)

    class Meta:
        app_label = "mcms_data"

def test_internal_resolver_returns_registered_source():
    registry = DataRegistry()

    post_model = Post(title="Title")

    registry.register(
        "posts",
        Post,
    )

    resolver = InternalDataSourceResolver(
        registry,
    )

    context = DataContext(
        type=DataContextType.INTERNAL,
        source="posts",
        context="post",
    )

    runtime_context = RuntimeDataContext()

    result = resolver.resolve(
        context,
        runtime_context,
    )

    assert result.model is Post