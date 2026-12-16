"""
Data value resolution.
"""

from collections.abc import Callable

from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.data.expressions.base import DataExpression


class DataValueResolver:
    """
    Resolves values against a runtime data context.

    Static values are returned unchanged. Values matching the MCMS
    data-expression syntax are resolved against the runtime context.
    """

    def resolve(
        self,
        value: object,
        context: RuntimeDataContext | None,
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

        expressions = DataExpression.parse(value)

        if expressions is None:
            return value

        if type(expressions) is list:
            result = ""
            if len(expressions) > 1:
                for expression in expressions:
                    if type(expression) is str:
                        result += expression
                    elif type(expression) == DataExpression:
                        result += str(expression.resolve(context))
            return result

        if type(expressions) == DataExpression:
            return expressions.resolve(context)

    def resolve_text(
        self,
        value: str,
        context: RuntimeDataContext | None,
        escape: Callable[[str], str],
    ) -> str:
        """
        Resolve a text template, passing every part through ``escape``.

        Both the author's literal text and each resolved data value are
        escaped, so a value such as ``<script>`` stored in the database is
        shown as text instead of being run by the browser.

        Parameters
        ----------
        value:
            The text template, e.g. ``"Hello --user.name--"``.
        context:
            Runtime data context used to resolve expressions.
        escape:
            Function that makes a string safe for its destination, usually
            ``html.escape``.

        Returns
        -------
        str
            The resolved, escaped text.
        """

        expressions = DataExpression.parse(value)

        if expressions is None:
            return escape(value)

        if isinstance(expressions, DataExpression):
            return escape(str(expressions.resolve(context)))

        return "".join(
            escape(str(part.resolve(context)))
            if isinstance(part, DataExpression)
            else escape(part)
            for part in expressions
        )
