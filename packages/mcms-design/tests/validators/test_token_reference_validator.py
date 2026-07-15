import pytest

from mcms_design.exceptions import DesignValidationError
from mcms_design.validators.token_reference import TokenReferenceValidator

def test_validate_valid_identifier():
    TokenReferenceValidator.validate(
        "colors.primary"
    )

def test_validate_nested_identifier():
    TokenReferenceValidator.validate(
        "button.primary.background"
    )

def test_validate_identifier_with_underscore():
    TokenReferenceValidator.validate(
        "colors.blue_500"
    )

def test_validate_identifier_with_hyphen():
    TokenReferenceValidator.validate(
        "colors.blue-500"
    )

def test_validate_empty_identifier():
    with pytest.raises(DesignValidationError):
        TokenReferenceValidator.validate("")

def test_validate_identifier_with_leading_whitespace():
    with pytest.raises(DesignValidationError):
        TokenReferenceValidator.validate(
            " colors.primary"
        )

def test_validate_identifier_with_trailing_whitespace():
    with pytest.raises(DesignValidationError):
        TokenReferenceValidator.validate(
            "colors.primary "
        )

def test_validate_identifier_starts_with_dot():
    with pytest.raises(DesignValidationError):
        TokenReferenceValidator.validate(
            ".colors.primary"
        )

def test_validate_identifier_ends_with_dot():
    with pytest.raises(DesignValidationError):
        TokenReferenceValidator.validate(
            "colors.primary."
        )

def test_validate_identifier_contains_consecutive_dots():
    with pytest.raises(DesignValidationError):
        TokenReferenceValidator.validate(
            "colors..primary"
        )

def test_validate_identifier_with_invalid_character():
    with pytest.raises(DesignValidationError):
        TokenReferenceValidator.validate(
            "colors.primary!"
        )

def test_validate_identifier_with_space():
    with pytest.raises(DesignValidationError):
        TokenReferenceValidator.validate(
            "colors.my token"
        )

def test_validate_identifier_starts_with_number():
    with pytest.raises(DesignValidationError):
        TokenReferenceValidator.validate(
            "colors.500blue"
        )