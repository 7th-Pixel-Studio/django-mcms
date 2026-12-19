"""Identifier (mcms.design.validators)."""

import re

from mcms.design.exceptions import DesignValidationError


class IdentifierValidator:
    """
    Utility validator for design identifiers.
    """

    SEGMENT_PATTERN = re.compile(r"^[A-Za-z_][A-Za-z0-9_-]*$")
    #: Later segments may start with a digit (``space.2xl`` → ``--space-2xl``).
    INNER_SEGMENT_PATTERN = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_-]*$")

    @classmethod
    def validate_segment(
        cls,
        value: str,
    ) -> None:
        """Raise ``DesignValidationError`` unless ``value`` is a valid name segment."""
        if not cls.SEGMENT_PATTERN.fullmatch(value):
            raise DesignValidationError(f"Invalid identifier segment '{value}'.")

    @classmethod
    def validate_dotted_identifier(
        cls,
        value: str,
    ) -> None:
        """Validate dotted identifier."""
        first, *rest = value.split(".")
        cls.validate_segment(first)
        for segment in rest:
            if not cls.INNER_SEGMENT_PATTERN.fullmatch(segment):
                raise DesignValidationError(f"Invalid identifier segment '{segment}'.")
