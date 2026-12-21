"""
The six baseline themes ship as seed bundles and are sound (M4c).

* Each bundle has a theme that passes the theme checker with no warnings.
* Text, links and accent buttons meet WCAG AA contrast (4.5:1).
* Every node of the sample layout and page is valid for its component.
* The themes differ from each other (they are not six copies).
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from mcms.components.builtin import register_builtin_components
from mcms.components.registry import ComponentRegistry
from mcms.design.checker import check_theme
from mcms.render.serialization import RenderTreeSerializer
from mcms.seeds.bundle import BUILTIN_BUNDLES_DIR, read_bundle

NAMES = ["business", "editorial", "portfolio", "product", "community", "minimal"]
BUNDLES = [BUILTIN_BUNDLES_DIR / f"baseline-{name}" for name in NAMES]

#: Foreground/background pairs that carry text.
TEXT_PAIRS = [
    ("text", "page"),
    ("text", "surface"),
    ("text", "surface-alt"),
    ("text-muted", "page"),
    ("text-muted", "surface"),
    ("link", "page"),
    ("link", "surface"),
    ("on-accent", "accent"),
    ("on-accent", "accent-hover"),
    ("text-inverse", "text"),
]


def _colours(bundle: Path) -> dict[str, str]:
    theme = json.loads((bundle / "theme.json").read_text(encoding="utf-8"))
    return {name: token["value"] for name, token in theme["tokens"]["color"].items()}


def _luminance(colour: str) -> float:
    channels = [int(colour[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [
        c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels
    ]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast(first: str, second: str) -> float:
    """WCAG contrast ratio of two #RRGGBB colours."""
    lighter, darker = sorted((_luminance(first), _luminance(second)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


def test_contrast_helper() -> None:
    assert round(contrast("#000000", "#FFFFFF"), 1) == 21.0


@pytest.mark.parametrize("bundle", BUNDLES, ids=NAMES)
def test_the_manifest_reads(bundle: Path) -> None:
    parsed = read_bundle(bundle)

    assert parsed.identifier == bundle.name
    assert parsed.theme is not None
    assert [page.path for page in parsed.pages] == ["/"]


@pytest.mark.parametrize("bundle", BUNDLES, ids=NAMES)
def test_the_theme_passes_the_checker(bundle: Path) -> None:
    data = json.loads((bundle / "theme.json").read_text(encoding="utf-8"))

    assert check_theme(data) == []
    assert data["metadata"]["identifier"] == bundle.name


@pytest.mark.parametrize("bundle", BUNDLES, ids=NAMES)
@pytest.mark.parametrize(("foreground", "background"), TEXT_PAIRS)
def test_text_meets_wcag_aa(bundle: Path, foreground: str, background: str) -> None:
    colours = _colours(bundle)

    ratio = contrast(colours[foreground], colours[background])

    assert ratio >= 4.5, f"{foreground} on {background}: {ratio:.2f}:1"


@pytest.mark.parametrize("bundle", BUNDLES, ids=NAMES)
@pytest.mark.parametrize("name", ["layouts/main.json", "pages/home.json"])
def test_every_node_is_valid(bundle: Path, name: str) -> None:
    registry = ComponentRegistry()
    register_builtin_components(registry)
    tree = RenderTreeSerializer().from_json((bundle / name).read_text(encoding="utf-8"))

    tree.validate()
    for node_id in tree.subtree_ids(tree.root_id):
        node = tree.get_node(node_id)
        registry.get(node.component_id).validate_values(node.values)


def test_the_themes_differ() -> None:
    accents = {_colours(bundle)["accent"] for bundle in BUNDLES}
    pages = {_colours(bundle)["page"] for bundle in BUNDLES}

    assert len(accents) == len(BUNDLES)
    assert len(pages) >= 4


def _nodes(tree: dict[str, object]) -> list[dict[str, object]]:
    """Every node of a stored tree (its JSON form), depth first."""
    found = [tree]
    for child in tree.get("children") or []:  # type: ignore[attr-defined]
        found.extend(_nodes(child))
    return found


@pytest.mark.parametrize("bundle", BUNDLES, ids=NAMES)
def test_pages_use_the_themes_animations_and_effects(bundle: Path) -> None:
    """M8: the sample pages animate and use effects, all declared by their theme."""
    theme = json.loads((bundle / "theme.json").read_text(encoding="utf-8"))
    animations, effects = set(), set()
    for name in ("layouts/main.json", "pages/home.json"):
        tree = json.loads((bundle / name).read_text(encoding="utf-8"))["tree"]
        for node in _nodes(tree):
            values = node["values"]
            assert isinstance(values, dict)
            if values.get("motion"):
                animations.add(values["motion"])
            effects.update((node.get("style") or {}).get("effects") or [])  # type: ignore[union-attr]

    assert animations and animations <= set(theme["animations"])
    assert effects and effects <= set(theme["effects"])


def test_the_bundles_match_the_build_script(tmp_path: Path) -> None:
    """The bundles are generated: change scripts/build_baseline_bundles.py, not them."""
    import importlib.util

    script = (
        Path(__file__).resolve().parents[2] / "scripts" / "build_baseline_bundles.py"
    )
    spec = importlib.util.spec_from_file_location("build_baseline_bundles", script)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.OUT = tmp_path
    module.build()

    for bundle in BUNDLES:
        for name in (
            "manifest.json",
            "theme.json",
            "layouts/main.json",
            "pages/home.json",
        ):
            built = (tmp_path / bundle.name / name).read_text(encoding="utf-8")
            assert built == (bundle / name).read_text(encoding="utf-8"), (
                f"{bundle.name}/{name}"
            )
