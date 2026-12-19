"""
Tests for the built-in Main component.
"""

from mcms.components.components.structure import MAIN


def test_main_has_expected_identifier() -> None:
    """
    The Main component should expose its stable identifier.
    """
    assert MAIN.metadata.identifier == "main"


def test_main_has_expected_label() -> None:
    """
    The Main component should expose its human-readable label.
    """
    assert MAIN.metadata.label == "Main"


def test_main_uses_main_html_tag() -> None:
    """
    The Main component should render as an main element.
    """
    assert MAIN.html_tag == "main"


def test_main_has_no_content_field() -> None:
    """
    The Main component should not define a content field.

    Its contents are represented by child RenderNodes.
    """
    assert MAIN.content_field is None
