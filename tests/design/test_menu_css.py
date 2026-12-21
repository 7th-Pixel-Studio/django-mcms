"""Menus in every theme's CSS (M12c): narrow screens first, a row from ``md``."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from typing import Any

from mcms.design.menu import FALLBACK_QUERY, menu_breakpoint_query, menu_css
from tests.design.conftest_helpers import design_manager

DEFAULT_THEME = (
    Path(__file__).resolve().parents[2]
    / "src"
    / "mcms"
    / "design"
    / "themes"
    / "default-theme.json"
)


def _theme(**breakpoints: str) -> Any:
    items = {name: SimpleNamespace(query=query) for name, query in breakpoints.items()}
    return SimpleNamespace(breakpoints=SimpleNamespace(items=items.items))


def test_menus_are_a_row_from_the_md_breakpoint() -> None:
    assert (
        menu_breakpoint_query(_theme(sm="(min-width: 30rem)", md="(min-width: 50rem)"))
        == "(min-width: 50rem)"
    )
    assert (
        menu_breakpoint_query(_theme(sm="(min-width: 30rem)")) == "(min-width: 30rem)"
    )
    assert menu_breakpoint_query(_theme()) == FALLBACK_QUERY


def test_every_theme_s_css_has_the_menu_rules_before_its_styles() -> None:
    manager = design_manager()
    css = manager.create_context(manager.importer.import_file(DEFAULT_THEME)).compile()

    assert menu_css("(min-width: 48rem)") in css
    assert css.index(".menu__list") < css.index(".body, body {")


def test_an_open_menu_is_a_panel_over_the_page_on_narrow_screens() -> None:
    css = menu_css("(min-width: 48rem)")
    narrow, wide = css.split("@media (min-width: 48rem)")

    assert "position: fixed;" in narrow and "var(--mcms-menu-top, 4rem)" in narrow
    assert "position: static;" in wide  # a row again on wide screens
