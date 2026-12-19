"""
Tests for the built-in Column component.
"""

from mcms.components.components.layout import COLUMN


def test_column_has_expected_identifier() -> None:
    """
    The Column component should expose its stable identifier.
    """
    assert COLUMN.metadata.identifier == "column"


def test_column_has_expected_label() -> None:
    """
    The Column component should expose its human-readable label.
    """
    assert COLUMN.metadata.label == "Column"


def test_column_uses_div_html_tag() -> None:
    """
    The Column component should render as a div element.
    """
    assert COLUMN.html_tag == "div"


def test_column_has_no_content_field() -> None:
    """
    The Column component should not define a textual content field.

    Its content is supplied by child RenderNodes.
    """
    assert COLUMN.content_field is None
