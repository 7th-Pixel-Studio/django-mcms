"""Animations are compiled and themes' own breakpoints are used (C15, C16; M4a)."""

from __future__ import annotations

import json
from pathlib import Path

from mcms.design.roles import DEFAULT_BREAKPOINTS
from tests.design.conftest_helpers import design_manager

DEFAULT_THEME = Path(__file__).parents[3] / "src/mcms/design/themes/default-theme.json"


def _compile(data: dict) -> str:  # type: ignore[type-arg]
    manager = design_manager()
    theme = manager.importer.import_dict(data)
    return str(manager.create_context(theme).compile())


def _theme() -> dict:  # type: ignore[type-arg]
    return json.loads(DEFAULT_THEME.read_text(encoding="utf-8"))  # type: ignore[no-any-return]


def test_animations_become_keyframes() -> None:
    css = _compile(_theme())

    assert "@keyframes spin" in css
    assert "@keyframes fade-in" in css


def test_custom_breakpoints_are_compiled_in_declared_order() -> None:
    data = _theme()
    data["metadata"]["responsive"]["breakpoints"] |= {
        "tablet": "(min-width: 50rem)",
        "desktop": "(min-width: 70rem)",
    }
    data["styles"]["button"]["responsive"] = {
        "desktop": {"properties": {"margin": "2px"}},
        "tablet": {"properties": {"margin": "1px"}},
    }

    css = _compile(data)

    assert "(min-width: 50rem)" in css
    assert css.index("(min-width: 50rem)") < css.index("(min-width: 70rem)")


def test_default_breakpoints_do_not_overlap() -> None:
    queries = list(DEFAULT_BREAKPOINTS.values())

    assert all(query.startswith("(min-width:") for query in queries)
    widths = [float(query.split(":")[1].strip(" rem)")) for query in queries]
    assert widths == sorted(widths) and len(set(widths)) == len(widths)


def test_themes_without_breakpoints_get_the_defaults() -> None:
    data = _theme()
    data["metadata"].pop("responsive")
    data["styles"]["button"]["responsive"] = {"md": {"properties": {"margin": "1px"}}}

    css = _compile(data)

    assert DEFAULT_BREAKPOINTS["md"] in css
