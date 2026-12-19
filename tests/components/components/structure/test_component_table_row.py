"""
Tests for the built-in Table Row component.
"""

from mcms.components.components.structure import TABLE_ROW


def test_table_row_has_expected_identifier() -> None:
    """
    The Table Row component should expose its stable_row identifier.
    """
    assert TABLE_ROW.metadata.identifier == "table_row"


def test_table_row_has_expected_label() -> None:
    """
    The Table Row component should expose its human-readable label.
    """
    assert TABLE_ROW.metadata.label == "Table Row"


def test_table_row_uses_tr_html_tag() -> None:
    """
    The Table Row component should render as a tr element.
    """
    assert TABLE_ROW.html_tag == "tr"


def test_table_row_has_no_content_field() -> None:
    """
    Table Row content should be represented by child RenderNodes.
    """
    assert TABLE_ROW.content_field is None
