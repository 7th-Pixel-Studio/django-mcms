"""
Data expression definitions.
"""

from dataclasses import dataclass

from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.data.exceptions import DataExpressionError


@dataclass(frozen=True, slots=True)
class DataExpression:
    """
    A reference to a value in the runtime data context.

    Examples
    --------
    --post.title--
    --post.author.name--
    """

    path: str

    CLOSURE = "--"
    NOT_MODIFER = "!"

    @classmethod
    def parse(
        cls,
        value: str,
    ) -> "DataExpression | list[DataExpression | str] | None":
        """
        Parse a string into a data expression.

        Returns None when the value is not a data expression.
        """

        if value.count(cls.CLOSURE) > 2:
            return [
                cls(expression) if "." in expression else expression
                for expression in value.split(cls.CLOSURE)
            ]

        if not (value.startswith(cls.CLOSURE) and value.endswith(cls.CLOSURE)):
            return None

        path = value[len(cls.CLOSURE) : -len(cls.CLOSURE)].strip()

        if not path:
            return None

        return cls(path=path)

    def resolve(
        self,
        context: RuntimeDataContext | None,
    ) -> object:
        """
        Resolve the expression against a runtime context.
        """
        not_modified = False
        new_path = self.path

        if self.path.startswith(self.NOT_MODIFER):
            not_modified = True
            new_path = self.path[len(self.NOT_MODIFER) :]

        parts = new_path.split(".")

        # Names starting with "_" are private or Python internals (for example
        # "__class__"); expressions must never reach them.
        for part in parts:
            if part.startswith("_"):
                raise DataExpressionError(
                    f"Data expression '{self.path}' uses '{part}'; "
                    "names starting with '_' are not allowed."
                )

        try:
            value = None
            if context:
                value = context.get(parts[0])
        except Exception:
            raise DataExpressionError("Invalid Attribute")

        for part in parts[1:]:
            value = self._resolve_part(
                value,
                part,
            )

        if not_modified:
            value = not value

        return value

    @staticmethod
    def _resolve_part(
        value: object,
        part: str,
    ) -> object:
        """
        Resolve a single path component.
        """

        if isinstance(value, dict):
            return value[part]

        try:
            return getattr(value, part)
        except Exception:
            raise DataExpressionError("Invalid Data Expression Attribute")
