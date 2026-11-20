"""
Tests for MCMS page enumerations.
"""

from mcms_pages.enums import PageStatus


def test_page_status_contains_expected_values() -> None:
    """
    Verify that PageStatus contains all supported page states.
    """

    assert PageStatus.DRAFT.value == "draft"
    assert PageStatus.PUBLISHED.value == "published"
    assert PageStatus.ARCHIVED.value == "archived"


def test_page_status_is_string_compatible() -> None:
    """
    Verify that PageStatus values can be used as strings.
    """

    assert PageStatus.DRAFT == "draft"
    assert PageStatus.PUBLISHED == "published"
    assert PageStatus.ARCHIVED == "archived"
