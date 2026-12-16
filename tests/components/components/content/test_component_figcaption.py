"""
Tests for the built-in Figcaption component.
"""

from mcms.components.components.content import FIGCAPTION


def test_figcaption_has_expected_identifier() -> None:
    """
    The Figcaption component should expose its stable identifier.
    """
    assert FIGCAPTION.metadata.identifier == "figcaption"


def test_figcaption_has_expected_label() -> None:
    """
    The Figcaption component should expose its human-readable label.
    """
    assert FIGCAPTION.metadata.label == "Figure Caption"


def test_figcaption_uses_figcaption_html_tag() -> None:
    """
    The Figcaption component should render as a figcaption element.
    """
    assert FIGCAPTION.html_tag == "figcaption"


def test_figcaption_uses_content_as_content_field() -> None:
    """
    The content field should provide the caption content.
    """
    assert FIGCAPTION.content_field == "content"
