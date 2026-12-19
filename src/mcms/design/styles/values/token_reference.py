"""Token reference (mcms.design.styles.values)."""

from dataclasses import dataclass

from mcms.design.styles.values.base import StyleValue
from mcms.design.validators.token_reference import TokenReferenceValidator


@dataclass(frozen=True, slots=True)
class TokenReference(StyleValue):
    """
    References a token within the active theme.
    """

    identifier: str

    def __post_init__(self) -> None:
        TokenReferenceValidator.validate(self.identifier)

    def __str__(self) -> str:
        return "token"
