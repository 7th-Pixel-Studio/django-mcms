"""
Tests for the built-in HorizontalRule component.
"""

from mcms.components.components.content import HORIZONTAL_RULE


def test_horizontal_rule_has_expected_identifier() -> None:
    """
    The HorizontalRule component should expose its stable identifier.
    """
    assert HORIZONTAL_RULE.metadata.identifier == "horizontal_rule"


def test_horizontal_rule_has_expected_label() -> None:
    """
    The HorizontalRule component should expose its human-readable label.
    """
    assert HORIZONTAL_RULE.metadata.label == "Horizontal Rule"


def test_horizontal_rule_uses_hr_html_tag() -> None:
    """
    The HorizontalRule component should render as an hr element.
    """
    assert HORIZONTAL_RULE.html_tag == "hr"


def test_horizontal_rule_has_no_content_field() -> None:
    """
    The HorizontalRule component should not define a content field.
    """
    assert HORIZONTAL_RULE.content_field is None
