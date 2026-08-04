from dataclasses import dataclass

from mcms_design.styles.values.base import StyleValue
from mcms_design.validators.identifier import IdentifierValidator
from mcms_design.exceptions import DesignValidationError

@dataclass(
    frozen=True,
    slots=True,
)
class Token:
    """
    Represents a design token.

    A token associates a unique identifier with a style value.
    """

    identifier: str

    value: StyleValue

    def __post_init__(self) -> None:
        IdentifierValidator.validate_dotted_identifier(
            self.identifier,
        )

        if not isinstance(
            self.value,
            StyleValue,
        ):
            raise DesignValidationError(
                "Token value must be a StyleValue."
            )

    @property
    def css_identifier(self) -> str:
        return "--" + self.identifier.replace(".", "-")