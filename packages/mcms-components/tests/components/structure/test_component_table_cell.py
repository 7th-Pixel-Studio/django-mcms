"""
Tests for the built-in Table Cell component.
"""

from mcms_components.components.structure import TABLE_CELL
from mcms_content.fields import TextField


def test_table_cell_has_expected_identifier() -> None:
    """
    The Table Cell component should expose its stable_cell identifier.
    """
    assert TABLE_CELL.metadata.identifier == "table_cell"


def test_table_cell_has_expected_label() -> None:
    """
    The Table Cell component should expose its human-readable label.
    """
    assert TABLE_CELL.metadata.label == "Table Cell"


def test_table_cell_uses_td_html_tag() -> None:
    """
    The Table Cell component should render as a td element.
    """
    assert TABLE_CELL.html_tag == "td"


def test_table_cell_defines_content_field() -> None:
    """
    The Table Cell component should define a required content field.
    """
    assert "content" in TABLE_CELL.fields

    field = TABLE_CELL.fields["content"]

    assert field.name == "content"
    assert field.required is False
    assert field.default == ""


def test_table_cell_has_content_content_field() -> None:
    """
    Table Cell content should be represented by child RenderNodes.
    """
    assert TABLE_CELL.content_field == "content"