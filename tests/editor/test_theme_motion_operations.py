"""
The theme editor's animation and effect operations, and the sample page's
Animations and Effects sections (M8).
"""

from __future__ import annotations

from pathlib import Path
from typing import Any
from unittest.mock import Mock

import pytest

from mcms.components.builtin import register_builtin_components
from mcms.components.registry import ComponentRegistry
from mcms.design.theme import Theme
from mcms.editor.endpoints import EndpointError
from mcms.editor.operations import apply_theme_operation, theme_section_name
from mcms.editor.theme_sample import theme_sample_tree
from tests.design.conftest_helpers import design_manager

DEFAULT_THEME = (
    Path(__file__).resolve().parents[2]
    / "src"
    / "mcms"
    / "design"
    / "themes"
    / "default-theme.json"
)
manager = design_manager()


def _theme() -> Theme:
    return manager.importer.import_file(DEFAULT_THEME)


def _apply(theme: Theme, section: str, **data: Any) -> None:
    apply_theme_operation(theme, section, data, importer=manager.importer, save=Mock())


@pytest.mark.parametrize(
    "section",
    [
        "animation",
        "animation_add",
        "animation_delete",
        "effect",
        "effect_add",
        "effect_delete",
    ],
)
def test_the_sections_are_known(section: str) -> None:
    assert theme_section_name({"section": section}) == section


def test_adding_changing_and_deleting_an_animation() -> None:
    theme = _theme()

    _apply(
        theme,
        "animation_add",
        identifier="pop",
        animation={"from": {"opacity": 0}, "to": {"opacity": "1"}},
    )
    assert theme.animations["pop"] == {"from": {"opacity": "0"}, "to": {"opacity": "1"}}

    _apply(theme, "animation", identifier="pop", animation={"50%": {"opacity": "0.5"}})
    assert theme.animations["pop"] == {"50%": {"opacity": "0.5"}}

    _apply(theme, "animation_delete", identifier="pop")
    assert "pop" not in theme.animations


@pytest.mark.parametrize(
    ("section", "data", "message"),
    [
        ("animation_add", {"identifier": "fade-in", "animation": {"to": {}}}, "exists"),
        ("animation_add", {"identifier": "Bad", "animation": {"to": {}}}, "lowercase"),
        ("animation", {"identifier": "nope", "animation": {"to": {}}}, "no animation"),
        ("animation_add", {"identifier": "pop", "animation": {}}, "keyframes"),
        ("animation_delete", {"identifier": "nope"}, "does not exist"),
        ("effect_add", {"identifier": "lift", "effect": {}}, "exists"),
        ("effect", {"identifier": "nope", "effect": {}}, "no effect"),
        ("effect_delete", {"identifier": "nope"}, "does not exist"),
    ],
)
def test_bad_requests_are_refused(
    section: str, data: dict[str, Any], message: str
) -> None:
    theme = _theme()

    with pytest.raises(EndpointError) as raised:
        _apply(theme, section, **data)

    assert raised.value.status == 422
    assert message in raised.value.message


def test_adding_and_changing_an_effect() -> None:
    theme = _theme()

    _apply(theme, "effect_add", identifier="dim", effect={})
    _apply(
        theme,
        "effect",
        identifier="dim",
        effect={
            "properties": {"opacity": "0.8"},
            "states": {"hover": {"properties": {"opacity": "1"}}},
            "extends": "ignored",
        },
    )

    effect = theme.effects["dim"]
    assert effect.properties == {"opacity": "0.8"}
    assert effect.states["hover"].properties == {"opacity": "1"}
    assert effect.extends is None

    _apply(theme, "effect_delete", identifier="dim")
    assert "dim" not in theme.effects


def test_the_sample_page_shows_each_animation_and_effect() -> None:
    registry = ComponentRegistry()
    register_builtin_components(registry)

    tree = theme_sample_tree(
        registry.items(), animations=["fade-in", "rise-in"], effects=["lift"]
    )

    animated = [
        node.values["motion"]
        for node in tree.nodes.values()
        if node.values.get("motion")
    ]
    with_effects = [
        node.style.effects
        for node in tree.nodes.values()
        if node.style is not None and node.style.effects
    ]
    assert animated == ["fade-in", "rise-in"]
    assert with_effects == [("lift",)]
    tree.validate_values(registry)


def test_without_animations_or_effects_there_are_no_such_sections() -> None:
    registry = ComponentRegistry()
    register_builtin_components(registry)

    tree = theme_sample_tree(registry.items())

    assert not any(node.values.get("motion") for node in tree.nodes.values())
