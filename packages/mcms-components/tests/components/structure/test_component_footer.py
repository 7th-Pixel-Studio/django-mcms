"""
Tests for the built-in Footer component.
"""

from mcms_components.components.structure import FOOTER


def test_footer_has_expected_identifier() -> None:
    """
    The Footer component should expose its stable identifier.
    """
    assert FOOTER.metadata.identifier == "footer"


def test_footer_has_expected_label() -> None:
    """
    The Footer component should expose its human-readable label.
    """
    assert FOOTER.metadata.label == "Footer"


def test_footer_uses_footer_html_tag() -> None:
    """
    The Footer component should render as an footer element.
    """
    assert FOOTER.html_tag == "footer"


def test_footer_has_no_content_field() -> None:
    """
    The Footer component should not define a content field.

    Its contents are represented by child RenderNodes.
    """
    assert FOOTER.content_field is None
