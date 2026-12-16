"""
Tests for the built-in Section component.
"""

from mcms.components.components.structure import SECTION


def test_section_has_expected_identifier() -> None:
    """
    The Section component should expose its stable identifier.
    """
    assert SECTION.metadata.identifier == "section"


def test_section_has_expected_label() -> None:
    """
    The Section component should expose its human-readable label.
    """
    assert SECTION.metadata.label == "Section"


def test_section_uses_section_html_tag() -> None:
    """
    The Section component should render as an section element.
    """
    assert SECTION.html_tag == "section"


def test_section_has_no_content_field() -> None:
    """
    The Section component should not define a content field.

    Its contents are represented by child RenderNodes.
    """
    assert SECTION.content_field is None
