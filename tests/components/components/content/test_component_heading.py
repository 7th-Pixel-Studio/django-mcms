"""
Tests for the built-in Heading component.
"""

import pytest

from mcms.components.components.content import HEADING
from mcms.components.html import HTMLTagMap
from mcms.content.exceptions import FieldValidationError


def test_heading_has_expected_identifier() -> None:
    """
    The Heading component should expose its stable identifier.
    """
    assert HEADING.metadata.identifier == "heading"


def test_heading_has_expected_label() -> None:
    """
    The Heading component should expose its human-readable label.
    """
    assert HEADING.metadata.label == "Heading"


def test_heading_uses_html_tag_map() -> None:
    """
    The Heading component should use an HTMLTagMap for its HTML element.
    """
    assert isinstance(HEADING.html_tag, HTMLTagMap)


def test_heading_uses_level_field_for_html_tag() -> None:
    """
    The Heading component should resolve its HTML tag from the level field.
    """
    assert isinstance(HEADING.html_tag, HTMLTagMap)

    assert HEADING.html_tag.field == "level"


def test_heading_resolves_h1() -> None:
    """
    Heading level 1 should resolve to an h1 element.
    """
    assert HEADING.resolve_html_tag({"level": 1}) == "h1"


def test_heading_resolves_h2() -> None:
    """
    Heading level 2 should resolve to an h2 element.
    """
    assert HEADING.resolve_html_tag({"level": 2}) == "h2"


def test_heading_resolves_h3() -> None:
    """
    Heading level 3 should resolve to an h3 element.
    """
    assert HEADING.resolve_html_tag({"level": 3}) == "h3"


def test_heading_resolves_h4() -> None:
    """
    Heading level 4 should resolve to an h4 element.
    """
    assert HEADING.resolve_html_tag({"level": 4}) == "h4"


def test_heading_resolves_h5() -> None:
    """
    Heading level 5 should resolve to an h5 element.
    """
    assert HEADING.resolve_html_tag({"level": 5}) == "h5"


def test_heading_resolves_h6() -> None:
    """
    Heading level 6 should resolve to an h6 element.
    """
    assert HEADING.resolve_html_tag({"level": 6}) == "h6"


def test_heading_defines_level_field() -> None:
    """
    The Heading component should define a level field.
    """
    assert "level" in HEADING.fields


def test_heading_level_defaults_to_two() -> None:
    """
    The Heading component should default to level 2.
    """
    assert HEADING.fields["level"].default == 2


def test_heading_level_rejects_invalid_value() -> None:
    """
    The level field should reject values outside the supported levels.
    """
    field = HEADING.fields["level"]

    with pytest.raises(FieldValidationError):
        field.validate(7)


def test_heading_defines_content_field() -> None:
    """
    The Heading component should define a required content field.
    """
    assert "content" in HEADING.fields

    field = HEADING.fields["content"]

    assert field.name == "content"
    assert field.required is True


def test_heading_uses_content_as_content_field() -> None:
    """
    The content field should provide the heading's textual content.
    """
    assert HEADING.content_field == "content"


def test_heading_content_accepts_strings() -> None:
    """
    The content field should accept string values.
    """
    field = HEADING.fields["content"]

    field.validate("Welcome")


def test_heading_content_rejects_non_strings() -> None:
    """
    The content field should reject non-string values.
    """
    field = HEADING.fields["content"]

    with pytest.raises(FieldValidationError):
        field.validate(123)


def test_heading_content_rejects_missing_value() -> None:
    """
    The required content field should reject None.
    """
    field = HEADING.fields["content"]

    with pytest.raises(FieldValidationError):
        field.validate(None)
