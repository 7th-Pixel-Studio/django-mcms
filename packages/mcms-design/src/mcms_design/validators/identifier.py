import re

from mcms_design.exceptions import DesignValidationError


class IdentifierValidator:
    """
    Utility validator for design identifiers.
    """

    SEGMENT_PATTERN = re.compile(
        r"^[A-Za-z_][A-Za-z0-9_-]*$"
    )

    @classmethod
    def validate_segment(
        cls,
        value: str,
    ) -> None:
        if not cls.SEGMENT_PATTERN.fullmatch(value):
            raise DesignValidationError(
                f"Invalid identifier segment '{value}'."
            )

    @classmethod
    def validate_dotted_identifier(
        cls,
        value: str,
    ) -> None:
        for segment in value.split("."):
            cls.validate_segment(segment)