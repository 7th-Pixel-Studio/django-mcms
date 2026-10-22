"""
Context data source resolver.
"""

from mcms_data.contexts import DataContext
from mcms_data.contexts.runtime import RuntimeDataContext
from mcms_data.expressions.base import DataExpression
from mcms_data.resolvers.base import DataSourceResolver


class ContextDataSourceResolver(DataSourceResolver):
    """
    Resolves data from an existing runtime context.
    """

    def resolve(
        self,
        context: DataContext,
        runtime_context: RuntimeDataContext,
    ) -> object:
        expression = DataExpression.parse(
            context.source,
        )

        if expression is None:
            return None
            raise ValueError(
                "Context data source must contain "
                "a valid data expression."
            )

        return expression.resolve(
            runtime_context,
        )