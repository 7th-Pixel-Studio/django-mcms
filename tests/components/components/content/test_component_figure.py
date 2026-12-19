"""
Tests for the built-in Figure component.
"""

from mcms.components.components.content import FIGURE


def test_figure_has_expected_identifier() -> None:
    """
    The Figure component should expose its stable identifier.
    """
    assert FIGURE.metadata.identifier == "figure"


def test_figure_has_expected_label() -> None:
    """
    The Figure component should expose its human-readable label.
    """
    assert FIGURE.metadata.label == "Figure"


def test_figure_uses_figure_html_tag() -> None:
    """
    The Figure component should render as a figure element.
    """
    assert FIGURE.html_tag == "figure"


def test_figure_has_no_content_field() -> None:
    """
    Figure content should be represented by child RenderNodes.
    """
    assert FIGURE.content_field is None
