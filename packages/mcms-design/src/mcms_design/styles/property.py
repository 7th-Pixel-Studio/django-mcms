from dataclasses import dataclass

from mcms_design.styles.values.base import StyleValue
from mcms_design.validators.identifier import IdentifierValidator


@dataclass(
    frozen=True,
    slots=True,
)
class StyleProperty:
    """
    Represents a registered style property.

    Style properties describe the metadata for a style attribute,
    including the type of value it accepts.
    """

    identifier: str

    accepted_value_type:  type[StyleValue] | tuple[type[StyleValue]]

    def __post_init__(self) -> None:
        IdentifierValidator.validate_dotted_identifier(
            self.identifier,
        )