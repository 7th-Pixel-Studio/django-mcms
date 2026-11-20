"""
Tests for the built-in Row component.
"""

from mcms_components.components.layout import ROW


def test_row_has_expected_identifier() -> None:
    """
    The Row component should expose its stable identifier.
    """
    assert ROW.metadata.identifier == "row"


def test_row_has_expected_label() -> None:
    """
    The Row component should expose its human-readable label.
    """
    assert ROW.metadata.label == "Row"


def test_row_uses_div_html_tag() -> None:
    """
    The Row component should render as a div element.
    """
    assert ROW.html_tag == "div"


def test_row_has_no_content_field() -> None:
    """
    The Row component should not define a textual content field.

    Its content is supplied by child RenderNodes.
    """
    assert ROW.content_field is None
