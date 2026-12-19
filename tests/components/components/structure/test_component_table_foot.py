"""
Tests for the built-in Table Foot component.
"""

from mcms.components.components.structure import TABLE_FOOT


def test_table_foot_has_expected_identifier() -> None:
    """
    The Table Foot component should expose its stable_foot identifier.
    """
    assert TABLE_FOOT.metadata.identifier == "table_foot"


def test_table_foot_has_expected_label() -> None:
    """
    The Table Foot component should expose its human-readable label.
    """
    assert TABLE_FOOT.metadata.label == "Table Foot"


def test_table_foot_uses_tfoot_html_tag() -> None:
    """
    The Table Foot component should render as a tfoot element.
    """
    assert TABLE_FOOT.html_tag == "tfoot"


def test_table_foot_has_no_content_field() -> None:
    """
    Table Foot content should be represented by child RenderNodes.
    """
    assert TABLE_FOOT.content_field is None
