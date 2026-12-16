"""
Tests for the built-in Table component.
"""

from mcms.components.components.structure import TABLE


def test_table_has_expected_identifier() -> None:
    """
    The Table component should expose its stable identifier.
    """
    assert TABLE.metadata.identifier == "table"


def test_table_has_expected_label() -> None:
    """
    The Table component should expose its human-readable label.
    """
    assert TABLE.metadata.label == "Table"


def test_table_uses_table_html_tag() -> None:
    """
    The Table component should render as a table element.
    """
    assert TABLE.html_tag == "table"


def test_table_has_no_content_field() -> None:
    """
    Table content should be represented by child RenderNodes.
    """
    assert TABLE.content_field is None
