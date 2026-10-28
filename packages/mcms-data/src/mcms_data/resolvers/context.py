"""
Context data source resolver.
"""

from mcms_data.contexts import DataContext
from mcms_data.contexts.runtime import RuntimeDataContext
from mcms_data.expressions.base import DataExpression
from mcms_data.resolvers.base import DataSourceResolver
from mcms_data.expressions.resolver import DataValueResolver


class ContextDataSourceResolver(DataSourceResolver):
    """
    Resolves data from an existing runtime context.
    """

    def resolve(
        self,
        context: DataContext,
        runtime_context: RuntimeDataContext,
    ) -> object:
        resolver = DataValueResolver()
        return resolver.resolve(
            context.source,
            runtime_context
        )
        expressions = DataExpression.parse(
            context.source,
        )

        if expressions is None:
            return None
            # raise ValueError(
            #     "Context data source must contain "
            #     "a valid data expression."
            # )

        return expressions.resolve(runtime_context)

        result = None
        if len(expressions) > 1:
            for expression in expressions:
                result += expression.resolve(context)
        else:
            result = expressions[0].resolve(context)

        return result