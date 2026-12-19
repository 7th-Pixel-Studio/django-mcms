"""
Tests for the built-in Table Body component.
"""

from mcms.components.components.structure import TABLE_BODY


def test_table_body_has_expected_identifier() -> None:
    """
    The Table Body component should expose its stable_body identifier.
    """
    assert TABLE_BODY.metadata.identifier == "table_body"


def test_table_body_has_expected_label() -> None:
    """
    The Table Body component should expose its human-readable label.
    """
    assert TABLE_BODY.metadata.label == "Table Body"


def test_table_body_uses_tbody_html_tag() -> None:
    """
    The Table Body component should render as a tbody element.
    """
    assert TABLE_BODY.html_tag == "tbody"


def test_table_body_has_no_content_field() -> None:
    """
    Table Body content should be represented by child RenderNodes.
    """
    assert TABLE_BODY.content_field is None
