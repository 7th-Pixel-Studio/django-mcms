"""Literal (mcms.design.styles.values)."""

from abc import abstractmethod

from mcms.design.styles.values.base import StyleValue


class LiteralValue(StyleValue):
    """
    Base class for all literal design values.
    """

    def __post_init__(self) -> None:
        self._validate()

    @abstractmethod
    def _validate(self) -> None:
        """
        Validate the literal value.
        """

    def __str__(self) -> str:
        return "literal"
