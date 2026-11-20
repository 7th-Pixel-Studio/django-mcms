"""
Tests for the built-in Navigation component.
"""

from mcms_components.components.structure import NAVIGATION


def test_navigation_has_expected_identifier() -> None:
    """
    The Navigation component should expose its stable identifier.
    """
    assert NAVIGATION.metadata.identifier == "navigation"


def test_navigation_has_expected_label() -> None:
    """
    The Navigation component should expose its human-readable label.
    """
    assert NAVIGATION.metadata.label == "Navigation"


def test_navigation_uses_nav_html_tag() -> None:
    """
    The Navigation component should render as an nav element.
    """
    assert NAVIGATION.html_tag == "nav"


def test_navigation_has_no_content_field() -> None:
    """
    The Navigation component should not define a content field.

    Its contents are represented by child RenderNodes.
    """
    assert NAVIGATION.content_field is None
