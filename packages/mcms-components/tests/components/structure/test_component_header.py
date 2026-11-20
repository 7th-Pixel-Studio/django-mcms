"""
Tests for the built-in Header component.
"""

from mcms_components.components.structure import HEADER


def test_header_has_expected_identifier() -> None:
    """
    The Header component should expose its stable identifier.
    """
    assert HEADER.metadata.identifier == "header"


def test_header_has_expected_label() -> None:
    """
    The Header component should expose its human-readable label.
    """
    assert HEADER.metadata.label == "Header"


def test_header_uses_header_html_tag() -> None:
    """
    The Header component should render as an header element.
    """
    assert HEADER.html_tag == "header"


def test_header_has_no_content_field() -> None:
    """
    The Header component should not define a content field.

    Its contents are represented by child RenderNodes.
    """
    assert HEADER.content_field is None
