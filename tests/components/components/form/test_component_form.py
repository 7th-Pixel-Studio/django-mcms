"""
Tests for the built-in Form component.
"""

from mcms.components.components.form import FORM


def test_form_has_expected_identifier() -> None:
    """
    The Form component should expose its stable identifier.
    """
    assert FORM.metadata.identifier == "form"


def test_form_has_expected_label() -> None:
    """
    The Form component should expose its human-readable label.
    """
    assert FORM.metadata.label == "Form"


def test_form_uses_form_html_tag() -> None:
    """
    The Form component should render as a form element.
    """
    assert FORM.html_tag == "form"


def test_form_has_no_content_field() -> None:
    """
    Form content should be represented by child RenderNodes.
    """
    assert FORM.content_field is None
