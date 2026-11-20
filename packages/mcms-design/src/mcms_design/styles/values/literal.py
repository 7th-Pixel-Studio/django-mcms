from mcms_design.styles.values.base import StyleValue
from abc import abstractmethod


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

    def __str__(self):
        return "literal"
