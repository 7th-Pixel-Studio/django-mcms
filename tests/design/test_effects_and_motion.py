"""
Effects, element motion CSS and optional tokens in themes (M8).
"""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

from mcms.design.checker import check_theme
from mcms.design.css.compiler import CSSCompiler
from mcms.design.motion import BASE_CSS, MOTION_CSS
from mcms.design.styles.resolver import StyleResolver
from mcms.design.styles.style import Style
from tests.design.conftest_helpers import design_manager

DEFAULT_THEME = (
    Path(__file__).resolve().parents[2]
    / "src"
    / "mcms"
    / "design"
    / "themes"
    / "default-theme.json"
)


def _default() -> dict[str, Any]:
    data: dict[str, Any] = json.loads(DEFAULT_THEME.read_text(encoding="utf-8"))
    return data


def _messages(data: dict[str, Any]) -> list[str]:
    return [f"{problem.path}: {problem.message}" for problem in check_theme(data)]


def test_the_default_theme_has_effects_and_entrance_animations() -> None:
    data = _default()

    assert check_theme(data) == []
    assert {"lift", "glow", "grow", "raised", "glass"} <= set(data["effects"])
    assert {"rise-in", "zoom-in", "blur-in", "slide-in-left"} <= set(data["animations"])


def test_optional_tokens_are_known_but_not_required() -> None:
    data = _default()
    del data["tokens"]["motion"]["distance"]
    for name in ("rise-in", "slide-in-left", "slide-in-right"):
        del data["animations"][name]

    assert _messages(data) == []

    data["tokens"]["motion"]["duration-entrance"] = {"type": "string", "value": "x"}
    assert any("duration-entrance" in message for message in _messages(data))


def test_a_style_may_only_use_declared_effects() -> None:
    data = _default()
    data["styles"]["button"]["effects"] = ["sparkle"]

    assert _messages(data) == [
        "styles.button.effects: Effect 'sparkle' is not declared."
    ]


def test_effects_cannot_extend_or_nest_effects() -> None:
    data = _default()
    data["effects"]["odd"] = {"extends": "lift", "effects": ["lift"]}

    assert sorted(_messages(data)) == [
        "effects.odd.effects: An effect cannot have 'effects'.",
        "effects.odd.extends: An effect cannot have 'extends'.",
    ]


def test_effect_names_and_values_are_checked() -> None:
    data = _default()
    data["effects"]["Bad Name"] = {"properties": {"color": "url(x)"}}

    messages = _messages(data)
    assert any(message.startswith("effects.Bad Name:") for message in messages)
    assert any("url() is not allowed" in message for message in messages)


def test_effects_survive_export_and_import() -> None:
    manager = design_manager()
    theme = manager.importer.import_dict(_default())

    exported = manager.exporter.export_dict(theme)
    again = manager.importer.import_dict(copy.deepcopy(exported))

    assert again == theme
    assert exported["effects"]["lift"]["states"]["hover"]["properties"]["transform"]


def test_effects_compile_to_classes_with_their_states() -> None:
    manager = design_manager()
    css = manager.create_context(manager.importer.import_dict(_default())).compile()

    assert ".effect-lift {" in css
    assert ".effect-lift:hover {" in css
    assert css.index("/* Effects */") > css.index(".button {")


def test_a_styles_effects_are_merged_under_its_own_properties() -> None:
    manager = design_manager()
    theme = manager.importer.import_dict(_default())
    theme.styles.register(
        "promo",
        Style(properties={"box-shadow": "none"}, effects=("raised", "lift")),
    )

    css = CSSCompiler(StyleResolver()).compile(theme)
    rule = css[css.index(".promo {") :]
    rule = rule[: rule.index("}")]

    assert "box-shadow: none;" in rule  # the style's own value wins
    assert "transition-property: transform, box-shadow, border-color;" in rule
    assert ".promo:hover {" in css


def test_every_theme_gets_the_document_base_and_motion_rules() -> None:
    manager = design_manager()
    css = manager.create_context(manager.importer.import_dict(_default())).compile()

    assert BASE_CSS in css
    assert MOTION_CSS in css
    assert "prefers-reduced-motion: reduce" in css
    assert ".body, body {" in css
    assert css.index(BASE_CSS) < css.index(".body, body {")


def test_hidden_elements_stay_hidden_whatever_the_theme_says() -> None:
    # Themes give components a display (.stack, .article); a script that sets
    # the hidden attribute must still hide them.
    assert (
        '[hidden]:not([hidden="until-found"]) {\n    display: none !important;\n}'
        in BASE_CSS
    )
