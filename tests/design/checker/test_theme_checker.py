"""
The theme checker and role tokens (M4a, ADR-008 amended).
"""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

import pytest

from mcms.design.checker import check_theme, check_value, errors
from mcms.design.exceptions import ThemeCheckError
from mcms.design.roles import ROLE_TOKENS, role_token_names
from mcms.design.serialization.importer import JSONImporter
from tests.design.conftest_helpers import design_manager

DEFAULT_THEME = Path(__file__).parents[3] / "src/mcms/design/themes/default-theme.json"
SEED_THEMES = sorted(
    (Path(__file__).parents[3] / "mcms-demo/seeds").glob("*/theme.json")
)


def _theme() -> dict[str, Any]:
    return json.loads(DEFAULT_THEME.read_text(encoding="utf-8"))


def _messages(data: dict[str, Any]) -> list[str]:
    return [str(problem) for problem in errors(check_theme(data))]


@pytest.mark.parametrize(
    "path", [DEFAULT_THEME, *SEED_THEMES], ids=lambda p: p.parent.name
)
def test_bundled_themes_pass(path: Path) -> None:
    assert check_theme(json.loads(path.read_text(encoding="utf-8"))) == []


def test_there_are_51_role_tokens() -> None:
    assert len(role_token_names()) == 51
    assert "color.accent" in role_token_names()
    assert set(ROLE_TOKENS) == {
        "color",
        "font",
        "space",
        "size",
        "radius",
        "border",
        "shadow",
        "motion",
        "layout",
    }


def test_a_missing_role_token_is_an_error() -> None:
    data = _theme()
    del data["tokens"]["color"]["accent"]

    assert any("tokens.color.accent" in message for message in _messages(data))


def test_a_token_of_the_wrong_type_is_an_error() -> None:
    data = _theme()
    data["tokens"]["space"]["md"] = {"type": "color", "value": "#FFFFFF"}

    assert any("type 'length'" in message for message in _messages(data))


def test_extra_tokens_are_warnings() -> None:
    data = _theme()
    data["tokens"]["color"]["brand-purple"] = {"type": "color", "value": "#663399"}

    problems = check_theme(data)
    assert [problem.level for problem in problems] == ["warning"]


@pytest.mark.parametrize(
    ("kind", "value", "ok"),
    [
        ("color", "#FFF", True),
        ("color", "#FFFA", True),
        ("color", "#112233", True),
        ("color", "#11223380", True),
        ("color", "#12345", False),
        ("color", "rgba(0, 0, 0, 0.5)", False),
        ("color", "red", False),
        ("length", "1.5rem", True),
        ("length", "0", True),
        ("length", "-2px", True),
        ("length", "clamp(1rem, 2vw + 1rem, 3rem)", True),
        ("length", "clamp(1rem, 4vw, 3rem)", True),
        ("length", "calc(1rem + 2px)", False),
        ("length", "12", False),
        ("duration", "200ms", True),
        ("duration", "0.2s", True),
        ("duration", "fast", False),
        ("integer", 400, True),
        ("integer", "400", False),
        ("number", 1.5, True),
        ("string", "Inter, sans-serif", True),
        ("string", "x; color: red", False),
        ("shadow", "0 1px 2px #0000001A", True),
        ("shadow", "0 1px 2px rgba(0,0,0,.1)", False),
        ("angle", "45deg", True),
    ],
)
def test_token_values(kind: str, value: object, ok: bool) -> None:
    assert (check_value(kind, value) is None) is ok


def test_style_references_must_exist() -> None:
    data = _theme()
    data["styles"]["button"]["properties"]["color"] = "var(--color-primary)"
    data["styles"]["card"]["extends"] = "nope"

    messages = _messages(data)
    assert any("--color-primary is not a token" in message for message in messages)
    assert any("Style 'nope' does not exist" in message for message in messages)


@pytest.mark.parametrize(
    "value",
    [
        "url(https://evil.example/x.png)",
        "rgba(0, 0, 0, 0.5)",
        "red; } body { display: none",
        "</style><script>",
        "expression(alert(1))",
    ],
)
def test_unsafe_style_values_are_errors(value: str) -> None:
    data = _theme()
    data["styles"]["button"]["properties"]["background"] = value

    assert _messages(data)


def test_responsive_styles_need_declared_breakpoints() -> None:
    data = _theme()
    data["styles"]["button"]["responsive"] = {"tablet": {"properties": {"margin": "0"}}}

    assert any("Breakpoint 'tablet'" in message for message in _messages(data))


def test_animation_names_and_keyframes() -> None:
    data = _theme()
    data["styles"]["button"]["properties"]["animation-name"] = "wobble"
    data["animations"]["bad"] = {"middle": {"opacity": "1"}}

    messages = _messages(data)
    assert any(
        "animation the theme does not declare" in message for message in messages
    )
    assert any("animations.bad.middle" in message for message in messages)


def test_import_refuses_themes_with_errors() -> None:
    data = _theme()
    del data["tokens"]["color"]

    with pytest.raises(ThemeCheckError) as caught:
        _importer().import_dict(data)

    assert caught.value.problems


def test_import_accepts_the_default_theme_with_clamp() -> None:
    data = copy.deepcopy(_theme())
    data["tokens"]["font"]["size-3xl"] = {
        "type": "length",
        "value": "clamp(2rem, 5vw + 1rem, 3.5rem)",
    }

    theme = _importer().import_dict(data)

    assert (
        str(theme.tokens.get("font.size-3xl").value)
        == "clamp(2rem, 5vw + 1rem, 3.5rem)"
    )


def _importer() -> JSONImporter:
    return design_manager().importer


# --- States and element styles (C57) ------------------------------------------


def test_element_styles_are_checked_without_a_theme() -> None:
    from mcms.design.checker import check_element_style

    assert (
        check_element_style(
            {
                "properties": {"margin-top": "var(--anything)"},
                "states": {"hover": {"properties": {"color": "#2563EB"}}},
                "responsive": {"md": {"properties": {"padding": "2rem"}}},
            }
        )
        == []
    )
    messages = [
        problem.message
        for problem in check_element_style(
            {"states": {"glow": {}}, "properties": {"x": "a;b"}}
        )
    ]
    assert any("is not a state" in message for message in messages)
    assert any("may not contain" in message for message in messages)


def test_theme_styles_may_only_use_known_states() -> None:
    from mcms.design.checker import STATES

    assert {"hover", "focus", "focus-visible", "active", "disabled", "invalid"} <= set(
        STATES
    )
