from unittest.mock import Mock

from mcms_data.contexts.base import DataContext, DataContextType
from mcms_data.contexts.runtime import RuntimeDataContext
from mcms_data.resolvers.resolver import DataResolver
from mcms_data.resolvers.base import DataSourceResolver

def test_data_resolver_dispatches_internal_source():
    internal_result = object()

    internal_resolver = Mock(
        spec=DataSourceResolver,
    )

    internal_resolver.resolve.return_value = (
        internal_result
    )

    resolver = DataResolver(
        {
            DataContextType.INTERNAL: internal_resolver,
        }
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

    assert result is internal_result

    internal_resolver.resolve.assert_called_once_with(
        context,
        runtime_context,
    )

def test_data_resolver_dispatches_context_source():
    context_result = object()

    context_resolver = Mock(
        spec=DataSourceResolver,
    )

    context_resolver.resolve.return_value = (
        context_result
    )

    resolver = DataResolver(
        {
            DataContextType.CONTEXT: context_resolver,
        }
    )

    context = DataContext(
        type=DataContextType.CONTEXT,
        source="--post.authors--",
        context="author",
    )

    runtime_context = RuntimeDataContext()

    result = resolver.resolve(
        context,
        runtime_context,
    )

    assert result is context_result

    context_resolver.resolve.assert_called_once_with(
        context,
        runtime_context,
    )