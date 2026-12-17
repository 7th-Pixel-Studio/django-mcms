"""The base of design value validators."""

from abc import ABC


class BaseValidator[T](ABC):  # noqa: B024  (a marker base; see below)
    """
    Base class for all validators; ``T`` is the kind of value validated.

    Each validator defines a ``validate`` class method; signatures differ (a
    length takes a number and a unit), so it is not declared here.
    """
