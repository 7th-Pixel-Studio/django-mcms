"""
Tests for the built-in Container component.
"""

from mcms_components.components.layout import CONTAINER


def test_container_has_expected_identifier() -> None:
    """
    The Container component should expose its stable identifier.
    """
    assert CONTAINER.metadata.identifier == "container"


def test_container_has_expected_label() -> None:
    """
    The Container component should expose its human-readable label.
    """
    assert CONTAINER.metadata.label == "Container"


def test_container_uses_div_html_tag() -> None:
    """
    The Container component should render as a div element.
    """
    assert CONTAINER.html_tag == "div"


def test_container_has_no_content_field() -> None:
    """
    The Container component should not define a textual content field.

    Its content is supplied by child RenderNodes.
    """
    assert CONTAINER.content_field is None
