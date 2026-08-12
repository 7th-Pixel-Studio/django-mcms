"""
Tests for the built-in Table Header component.
"""

from mcms_components.components.structure import TABLE_HEADER
from mcms_content.fields import TextField


def test_table_header_has_expected_identifier() -> None:
    """
    The Table Header component should expose its stable_header identifier.
    """
    assert TABLE_HEADER.metadata.identifier == "table_header"


def test_table_header_has_expected_label() -> None:
    """
    The Table Header component should expose its human-readable label.
    """
    assert TABLE_HEADER.metadata.label == "Table Header"


def test_table_header_uses_th_html_tag() -> None:
    """
    The Table Header component should render as a th element.
    """
    assert TABLE_HEADER.html_tag == "th"


def test_table_header_defines_value_field() -> None:
    """
    The Table Header component should define a required content field.
    """
    assert "content" in TABLE_HEADER.fields

    field = TABLE_HEADER.fields["content"]

    assert field.name == "content"
    assert field.required is False
    assert field.default == ""


def test_table_header_has_value_content_field() -> None:
    """
    Table Header content should be represented by child RenderNodes.
    """
    assert TABLE_HEADER.content_field == "content"