from django.db import models

from mcms.data.contexts.base import DataContext, DataContextType
from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.data.registry import DataRegistry
from mcms.data.resolvers.internal import InternalDataSourceResolver


class Post(models.Model):
    title = models.CharField(max_length=255)

    class Meta:
        app_label = "mcms_data"


def test_internal_resolver_returns_registered_source():
    registry = DataRegistry()

    Post(title="Title")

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
