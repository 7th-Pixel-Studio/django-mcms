import pytest

from mcms_design.styles.values.token_reference import TokenReference
from mcms_design.exceptions import DesignValidationError 

def test_construct():
    reference = TokenReference(
        "colors.primary"
    )

    assert reference.identifier == "colors.primary"

def test_empty_identifier():
    with pytest.raises(
        DesignValidationError,
    ):
        TokenReference("")

def test_identifier_starts_with_dot():
    with pytest.raises(
        DesignValidationError,
    ):
        TokenReference(".primary")

def test_identifier_ends_with_dot():
    with pytest.raises(
        DesignValidationError,
    ):
        TokenReference("primary.")

def test_identifier_contains_consecutive_dots():
    with pytest.raises(
        DesignValidationError,
    ):
        TokenReference(
            "colors..primary"
        )

def test_identifier_has_whitespace():
    with pytest.raises(
        DesignValidationError,
    ):
        TokenReference(
            " colors.primary "
        )

