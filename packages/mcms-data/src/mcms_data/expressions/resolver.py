"""
Data value resolution.
"""

from mcms_data.contexts.runtime import RuntimeDataContext
from mcms_data.expressions.base import DataExpression


class DataValueResolver:
    """
    Resolves values against a runtime data context.

    Static values are returned unchanged. Values matching the MCMS
    data-expression syntax are resolved against the runtime context.
    """

    def resolve(
        self,
        value: object,
        context: RuntimeDataContext,
    ) -> object:
        """
        Resolve a value against a runtime context.

        Parameters
        ----------
        value:
            Value to resolve.

        context:
            Runtime data context used to resolve expressions.

        Returns
        -------
        object
            Resolved value, or the original value when it is not
            a data expression.
        """

        if not isinstance(value, str):
            return value

        expression = DataExpression.parse(value)

        if expression is None:
            return value

        result = expression.resolve(context)

        return result