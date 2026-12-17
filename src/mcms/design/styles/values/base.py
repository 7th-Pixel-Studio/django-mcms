"""The base of every design value."""

from abc import ABC


class StyleValue(ABC):  # noqa: B024  (a marker base; subclasses define the rest)
    """
    Base class for all design values.

    A StyleValue represents a value within the MCMS design
    language. It is independent of any rendering target.
    """

    __slots__ = ()

    @property
    def type(self) -> str:
        """The token type this value serializes as (``"length"``, ``"color"``)."""
        raise NotImplementedError(f"{type(self).__name__} has no token type.")
