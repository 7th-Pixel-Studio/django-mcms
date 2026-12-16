"""
Tests for the built-in Sidebar component.
"""

from mcms.components.components.structure import SIDEBAR


def test_sidebar_has_expected_identifier() -> None:
    """
    The Sidebar component should expose its stable identifier.
    """
    assert SIDEBAR.metadata.identifier == "sidebar"


def test_sidebar_has_expected_label() -> None:
    """
    The Sidebar component should expose its human-readable label.
    """
    assert SIDEBAR.metadata.label == "Sidebar"


def test_sidebar_uses_aside_html_tag() -> None:
    """
    The Sidebar component should render as an aside element.
    """
    assert SIDEBAR.html_tag == "aside"


def test_sidebar_has_no_content_field() -> None:
    """
    The Sidebar component should not define a content field.

    Its contents are represented by child RenderNodes.
    """
    assert SIDEBAR.content_field is None
