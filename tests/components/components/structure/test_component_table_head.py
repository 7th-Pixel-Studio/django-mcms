"""
Tests for the built-in Table Head component.
"""

from mcms.components.components.structure import TABLE_HEAD


def test_table_head_has_expected_identifier() -> None:
    """
    The Table Head component should expose its stable_head identifier.
    """
    assert TABLE_HEAD.metadata.identifier == "table_head"


def test_table_head_has_expected_label() -> None:
    """
    The Table Head component should expose its human-readable label.
    """
    assert TABLE_HEAD.metadata.label == "Table Head"


def test_table_head_uses_thead_html_tag() -> None:
    """
    The Table Head component should render as a thead element.
    """
    assert TABLE_HEAD.html_tag == "thead"


def test_table_head_has_no_content_field() -> None:
    """
    Table Head content should be represented by child RenderNodes.
    """
    assert TABLE_HEAD.content_field is None
