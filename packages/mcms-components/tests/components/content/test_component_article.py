"""
Tests for the built-in Article component.
"""

from mcms_components.components.structure import ARTICLE


def test_article_has_expected_identifier() -> None:
    """
    The Article component should expose its stable identifier.
    """
    assert ARTICLE.metadata.identifier == "article"


def test_article_has_expected_label() -> None:
    """
    The Article component should expose its human-readable label.
    """
    assert ARTICLE.metadata.label == "Article"


def test_article_uses_aside_html_tag() -> None:
    """
    The Article component should render as an aside element.
    """
    assert ARTICLE.html_tag == "article"


def test_article_has_no_content_field() -> None:
    """
    The Article component should not define a content field.

    Its contents are represented by child RenderNodes.
    """
    assert ARTICLE.content_field is None
