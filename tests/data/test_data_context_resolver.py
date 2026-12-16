from mcms.data.contexts.base import DataContext, DataContextType
from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.data.resolvers.context import ContextDataSourceResolver


def test_context_resolver_resolves_expression():
    authors = object()

    runtime_context = RuntimeDataContext(
        values={
            "post": type(
                "Post",
                (),
                {"authors": authors},
            )(),
        },
    )

    resolver = ContextDataSourceResolver()

    context = DataContext(
        type=DataContextType.CONTEXT,
        source="--post.authors--",
        context="author",
    )

    result = resolver.resolve(
        context,
        runtime_context,
    )

    assert result is authors


def test_context_resolver_rejects_invalid_expression():
    """
    The data expression will return the source data
    """
    resolver = ContextDataSourceResolver()

    context = DataContext(
        type=DataContextType.CONTEXT,
        source="post.authors",
        context="author",
    )

    runtime_context = RuntimeDataContext()

    assert (
        resolver.resolve(
            context,
            runtime_context,
        )
        == "post.authors"
    )
