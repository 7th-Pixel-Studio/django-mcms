"""
Data expressions: ``--name.field--`` placeholders in component values.

An expression is two hyphens, a dotted path and two hyphens, with no spaces:
``--post.title--``, ``--item--``, ``--posts.items.0.title--``. A leading ``!``
negates the value (``--!post.published--``). Text may mix expressions and
words: ``"By --post.author.name-- on --post.date--"``. Anything else, such as
``"a -- b"`` or ``"--"``, is ordinary text.

Expressions read only what pages are allowed to see:

* keys of mappings, which includes database records (:class:`Record` shows
  only a source's allowed fields) and JSON data;
* positions in lists (``items.0``);
* fields of dataclasses (pagination details).

Methods, other attributes and names starting with ``_`` are never reachable.
"""

from __future__ import annotations

import dataclasses
import re
from collections.abc import Mapping
from dataclasses import dataclass

from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.data.exceptions import DataExpressionError, RuntimeContextError

#: ``--path--`` where path is dot-separated names or list positions.
EXPRESSION_PATTERN = re.compile(r"--(!?[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z0-9_]+)*)--")


@dataclass(frozen=True, slots=True)
class DataExpression:
    """
    A reference to a value in the runtime data context.

    Examples
    --------
    ``DataExpression("post.title")`` is written ``--post.title--`` in a value.
    """

    path: str

    CLOSURE = "--"
    NOT_MODIFIER = "!"

    @classmethod
    def parse(cls, value: str) -> DataExpression | list[DataExpression | str] | None:
        """
        Parse a value.

        Returns
        -------
        DataExpression
            When the whole value is one expression (its result keeps its type).
        list
            When text and expressions are mixed: literal strings and
            expressions in order.
        None
            When the value contains no expression.
        """
        matches = list(EXPRESSION_PATTERN.finditer(value))
        if not matches:
            return None
        if len(matches) == 1 and matches[0].span() == (0, len(value)):
            return cls(path=matches[0].group(1))

        parts: list[DataExpression | str] = []
        position = 0
        for match in matches:
            if match.start() > position:
                parts.append(value[position : match.start()])
            parts.append(cls(path=match.group(1)))
            position = match.end()
        if position < len(value):
            parts.append(value[position:])
        return parts

    @classmethod
    def contains_expression(cls, value: object) -> bool:
        """Return whether ``value`` is a string with at least one expression."""
        return isinstance(value, str) and EXPRESSION_PATTERN.search(value) is not None

    def resolve(self, context: RuntimeDataContext | None) -> object:
        """
        Resolve the expression against a runtime context.

        Raises
        ------
        DataExpressionError
            If a name is missing, not readable, or starts with ``_``.
        """
        negate = self.path.startswith(self.NOT_MODIFIER)
        path = self.path[len(self.NOT_MODIFIER) :] if negate else self.path
        parts = path.split(".")

        # Names starting with "_" are private or Python internals (for example
        # "__class__"); expressions must never reach them.
        for part in parts:
            if part.startswith("_"):
                raise DataExpressionError(
                    f"Data expression '{self.path}' uses '{part}'; "
                    "names starting with '_' are not allowed."
                )

        value: object = None
        if context is not None:
            try:
                value = context.get(parts[0])
            except RuntimeContextError as error:
                raise DataExpressionError(
                    f"'{parts[0]}' is not available here (in --{self.path}--)."
                ) from error

        for part in parts[1:]:
            value = self._resolve_part(value, part, self.path)

        return (not value) if negate else value

    @staticmethod
    def _resolve_part(value: object, part: str, path: str) -> object:
        """Read one step of the path, only where pages are allowed to read."""
        if isinstance(value, Mapping):
            try:
                return value[part]
            except KeyError as error:
                raise DataExpressionError(
                    f"'{part}' does not exist (in --{path}--)."
                ) from error
            except DataExpressionError as error:
                raise DataExpressionError(f"{error} (in --{path}--)") from error

        if isinstance(value, (list, tuple)) and part.isdigit():
            try:
                return value[int(part)]
            except IndexError as error:
                raise DataExpressionError(
                    f"Position {part} does not exist (in --{path}--)."
                ) from error

        if (
            dataclasses.is_dataclass(value)
            and not isinstance(value, type)
            and part in {item.name for item in dataclasses.fields(value)}
        ):
            return getattr(value, part)

        raise DataExpressionError(f"'{part}' cannot be read (in --{path}--).")
