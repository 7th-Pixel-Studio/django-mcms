"""
Tests for the built-in Grid component.
"""

from mcms.components.components.layout import GRID


def test_grid_has_expected_identifier() -> None:
    """
    The Grid component should expose its stable identifier.
    """
    assert GRID.metadata.identifier == "grid"


def test_grid_has_expected_label() -> None:
    """
    The Grid component should expose its human-readable label.
    """
    assert GRID.metadata.label == "Grid"


def test_grid_uses_div_html_tag() -> None:
    """
    The Grid component should render as a div element.
    """
    assert GRID.html_tag == "div"


def test_grid_has_no_content_field() -> None:
    """
    The Grid component should not define a textual content field.

    Its content is supplied by child RenderNodes.
    """
    assert GRID.content_field is None
