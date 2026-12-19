"""
Tests for the built-in HorizontalRule component.
"""

from mcms.components.components.content import BREAK


def test_break_has_expected_identifier() -> None:
    """
    The HorizontalRule component should expose its stable identifier.
    """
    assert BREAK.metadata.identifier == "break"


def test_break_has_expected_label() -> None:
    """
    The HorizontalRule component should expose its human-readable label.
    """
    assert BREAK.metadata.label == "Line Break"


def test_break_uses_br_html_tag() -> None:
    """
    The HorizontalRule component should render as an br element.
    """
    assert BREAK.html_tag == "br"


def test_break_has_no_content_field() -> None:
    """
    The HorizontalRule component should not define a content field.
    """
    assert BREAK.content_field is None
