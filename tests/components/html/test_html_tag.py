"""
Tests for MCMS HTML representation helpers.
"""

import pytest

from mcms.components.exceptions import ComponentTagUndefinedError
from mcms.components.html import HTMLTagMap


def test_html_tag_map_resolves_value() -> None:
    """
    HTMLTagMap should resolve a configured value to its HTML tag.
    """
    tag_map = HTMLTagMap(
        field="level",
        values={
            1: "h1",
            2: "h2",
        },
    )

    assert tag_map.resolve(1) == "h1"
    assert tag_map.resolve(2) == "h2"


def test_html_tag_map_rejects_unknown_value() -> None:
    """
    HTMLTagMap should reject values without a configured HTML tag.
    """
    tag_map = HTMLTagMap(
        field="level",
        values={
            1: "h1",
            2: "h2",
        },
    )

    with pytest.raises(ComponentTagUndefinedError):
        tag_map.resolve(3)


def test_html_tag_map_is_immutable() -> None:
    """
    HTMLTagMap should be immutable.
    """
    tag_map = HTMLTagMap(
        field="level",
        values={
            1: "h1",
        },
    )

    with pytest.raises(AttributeError):
        tag_map.field = "other"
