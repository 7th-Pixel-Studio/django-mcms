"""
Data expression definitions.
"""

from dataclasses import dataclass

from mcms_data.contexts.runtime import RuntimeDataContext
from mcms_data.exceptions import DataExpressionError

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

    PREFIX = "--"
    SUFFIX = "--"

    @classmethod
    def parse(
        cls,
        value: str,
    ) -> "DataExpression | None":
        """
        Parse a string into a data expression.

        Returns None when the value is not a data expression.
        """

        if not (
            value.startswith(cls.PREFIX)
            and value.endswith(cls.SUFFIX)
        ):
            return None

        path = value[
            len(cls.PREFIX):-len(cls.SUFFIX)
        ].strip()

        if not path:
            return None

        return cls(path=path)

    def resolve(
        self,
        context: RuntimeDataContext,
    ) -> object:
        """
        Resolve the expression against a runtime context.
        """

        parts = self.path.split(".")

        try:
            value = context.get(parts[0])
        except:
            value = "Failed to Load"
            return value
            raise DataExpressionError(f"Invalid Attribute")

        for part in parts[1:]:
            value = self._resolve_part(
                value,
                part,
            )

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
        except:
            raise DataExpressionError(f"Invalid Data Expression Attribute")