from mcms.data.contexts.base import DataContext, DataContextType
from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.data.resolvers.context import ContextDataSourceResolver


def test_context_resolver_resolves_expression():
    authors = object()

    runtime_context = RuntimeDataContext(
        values={
            "post": {"authors": authors},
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


def test_apps_can_add_context_types() -> None:
    """The pages app adds ``Search`` this way (M3c)."""
    from mcms.data.contexts.base import DataContextType as Type
    from mcms.data.resolvers.base import DataSourceResolver
    from mcms.data.resolvers.resolver import DataResolver

    class Fixed(DataSourceResolver):
        def resolve(
            self, context: DataContext, runtime_context: RuntimeDataContext
        ) -> object:
            return ["found"]

    resolver = DataResolver({})
    resolver.register(Type.SEARCH, Fixed())

    result = resolver.resolve(
        DataContext(type=Type.SEARCH, source="x", context="r"), RuntimeDataContext()
    )

    assert result == ["found"]
