"""Resolving component values that contain data expressions."""

from __future__ import annotations

from collections.abc import Callable

from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.data.expressions.base import DataExpression


def _text(value: object) -> str:
    """Return how a resolved value appears inside text (``None`` as nothing)."""
    return "" if value is None else str(value)


class DataValueResolver:
    """
    Resolve values against a runtime data context.

    Non-strings and strings without expressions are returned unchanged. A value
    that is exactly one expression resolves to the value itself (a list, a
    number, a record); a value mixing text and expressions resolves to text.
    """

    def resolve(self, value: object, context: RuntimeDataContext | None) -> object:
        """
        Resolve ``value``.

        Raises
        ------
        DataExpressionError
            If an expression cannot be resolved.
        """
        if not isinstance(value, str):
            return value

        parsed = DataExpression.parse(value)
        if parsed is None:
            return value
        if isinstance(parsed, DataExpression):
            return parsed.resolve(context)
        return "".join(
            _text(part.resolve(context)) if isinstance(part, DataExpression) else part
            for part in parsed
        )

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

        Raises
        ------
        DataExpressionError
            If an expression cannot be resolved.
        """
        parsed = DataExpression.parse(value)
        if parsed is None:
            return escape(value)
        if isinstance(parsed, DataExpression):
            return escape(_text(parsed.resolve(context)))
        return "".join(
            escape(_text(part.resolve(context)))
            if isinstance(part, DataExpression)
            else escape(part)
            for part in parsed
        )
