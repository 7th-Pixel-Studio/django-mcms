from abc import ABC


class StyleValue(ABC):
    """
    Base class for all design values.

    A StyleValue represents a value within the MCMS design
    language. It is independent of any rendering target.
    """
