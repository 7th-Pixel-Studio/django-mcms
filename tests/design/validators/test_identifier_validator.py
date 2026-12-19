import pytest

from mcms.design.exceptions import DesignValidationError
from mcms.design.validators.identifier import IdentifierValidator


def test_validate_segment_accepts_simple_identifier():
    IdentifierValidator.validate_segment("primary")


def test_validate_segment_accepts_identifier_with_numbers():
    IdentifierValidator.validate_segment("primary500")


def test_validate_segment_accepts_identifier_with_underscore():
    IdentifierValidator.validate_segment("primary_color")


def test_validate_segment_accepts_identifier_with_hyphen():
    IdentifierValidator.validate_segment("primary-color")


def test_validate_segment_accepts_identifier_starting_with_underscore():
    IdentifierValidator.validate_segment("_primary")


def test_validate_segment_rejects_empty_identifier():
    with pytest.raises(DesignValidationError):
        IdentifierValidator.validate_segment("")


def test_validate_segment_rejects_identifier_with_space():
    with pytest.raises(DesignValidationError):
        IdentifierValidator.validate_segment("primary color")


def test_validate_segment_rejects_identifier_with_special_character():
    with pytest.raises(DesignValidationError):
        IdentifierValidator.validate_segment("primary!")


def test_validate_segment_rejects_identifier_with_hash():
    with pytest.raises(DesignValidationError):
        IdentifierValidator.validate_segment("#primary")


def test_validate_segment_rejects_identifier_with_slash():
    with pytest.raises(DesignValidationError):
        IdentifierValidator.validate_segment("primary/color")


def test_validate_segment_rejects_identifier_with_period():
    with pytest.raises(DesignValidationError):
        IdentifierValidator.validate_segment("primary.color")


def test_validate_dotted_identifier_accepts_two_segments():
    IdentifierValidator.validate_dotted_identifier("colors.primary")


def test_validate_dotted_identifier_accepts_multiple_segments():
    IdentifierValidator.validate_dotted_identifier("button.primary.background")


def test_validate_dotted_identifier_accepts_mixed_identifier_types():
    IdentifierValidator.validate_dotted_identifier(
        "colors.primary_color.background-image"
    )


def test_validate_dotted_identifier_rejects_invalid_first_segment():
    with pytest.raises(DesignValidationError):
        IdentifierValidator.validate_dotted_identifier("500colors.primary")


def test_validate_dotted_identifier_rejects_invalid_middle_segment():
    with pytest.raises(DesignValidationError):
        IdentifierValidator.validate_dotted_identifier("colors.primary!.background")


def test_validate_dotted_identifier_allows_inner_segments_starting_with_digits():
    """``space.2xl`` is a role token (M4a); only the group must start with a letter."""
    IdentifierValidator.validate_dotted_identifier("space.2xl")
    with pytest.raises(DesignValidationError):
        IdentifierValidator.validate_dotted_identifier("2xl.space")


def test_validate_dotted_identifier_rejects_invalid_last_segment():
    with pytest.raises(DesignValidationError):
        IdentifierValidator.validate_dotted_identifier("colors.primary.background!")


def test_validate_dotted_identifier_rejects_empty_middle_segment():
    with pytest.raises(DesignValidationError):
        IdentifierValidator.validate_dotted_identifier("colors..primary")


def test_validate_dotted_identifier_rejects_leading_dot():
    with pytest.raises(DesignValidationError):
        IdentifierValidator.validate_dotted_identifier(".colors.primary")


def test_validate_dotted_identifier_rejects_trailing_dot():
    with pytest.raises(DesignValidationError):
        IdentifierValidator.validate_dotted_identifier("colors.primary.")
