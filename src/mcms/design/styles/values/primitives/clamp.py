"""A fluid length: ``clamp(min, preferred, max)`` (allowed by ADR-008, amended)."""

from __future__ import annotations

from dataclasses import dataclass

from mcms.design.exceptions import DesignValidationError
from mcms.design.styles.values.base import StyleValue


@dataclass(frozen=True, slots=True)
class ClampValue(StyleValue):
    """A length that scales between a minimum and a maximum, e.g. for headings."""

    expression: str

    def __post_init__(self) -> None:
        from mcms.design.checker import CLAMP

        if not CLAMP.fullmatch(self.expression.strip()):
            raise DesignValidationError(
                f"'{self.expression}' is not clamp(min, preferred, max) of lengths."
            )

    def __str__(self) -> str:
        return self.expression.strip()

    @property
    def type(self) -> str:
        """Serialized as a length token."""
        return "length"
