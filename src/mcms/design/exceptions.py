"""Exceptions raised by :mod:`mcms.design`."""

from typing import Any

from mcms.core.exceptions import MCMSError


# Design System Errors
class DesignSystemError(MCMSError):
    """Raised when a content cannot be loaded or initialized."""


class DesignValidationError(DesignSystemError):
    """Raised when a design value is invalid."""


class ThemeRepositoryError(DesignSystemError):
    """Raised when repository function fail"""


class ThemeCheckError(DesignValidationError):
    """A theme failed the theme checker; ``problems`` lists the errors."""

    def __init__(self, problems: "list[Any]") -> None:
        self.problems = list(problems)
        shown = "; ".join(str(problem) for problem in self.problems[:5])
        more = f" (and {len(self.problems) - 5} more)" if len(self.problems) > 5 else ""
        super().__init__(f"The theme has {len(self.problems)} error(s): {shown}{more}")
