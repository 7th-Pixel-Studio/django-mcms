"""
Seed bundles and ``manage.py mcms_seed`` (M1b).

Bundles are built in a temporary folder listed in ``MCMS_SEED_DIRS``.
"""

from __future__ import annotations

import json
from io import StringIO
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pytest
from django.contrib.sites.models import Site
from django.core.management import CommandError, call_command

from mcms.design.models.theme import ThemeModel
from mcms.layouts.models.layout import LayoutModel
from mcms.pages.enums import PageStatus
from mcms.pages.models.pages import PageModel
from mcms.pages.repository import PageRepository
from mcms.render.node import RenderNode
from mcms.render.serialization import RenderTreeSerializer
from mcms.render.tree import RenderTree
from mcms.runtime import DEFAULT_THEME_PATH, get_runtime
from mcms.seeds.bundle import SeedError, discover_bundles, get_bundle, read_bundle
from mcms.seeds.loader import load_bundle
from mcms.sites.models import SiteSettings

if TYPE_CHECKING:
    from pytest_django.fixtures import SettingsWrapper


def _write_tree(path: Path, *, layout: bool = False) -> None:
    """Write a tree; a layout's has its page content node (C69)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tree = RenderTree(root=RenderNode(component_id="container"))
    if layout:
        tree.add_child(tree.root_id, RenderNode("empty", {"layout-content": True}))
    RenderTreeSerializer().to_file(tree, path)


def _manifest(**overrides: Any) -> dict[str, Any]:
    manifest: dict[str, Any] = {
        "identifier": "starter",
        "name": "Starter",
        "description": "A test bundle.",
        "theme": "theme.json",
        "layouts": [
            {"identifier": "main", "name": "Main", "file": "layouts/main.json"}
        ],
        "pages": [
            {
                "identifier": "home",
                "title": "Home",
                "slug": "home",
                "path": "/home/",
                "layout": "main",
                "file": "pages/home.json",
            }
        ],
    }
    manifest.update(overrides)
    return manifest


def _make_bundle(root: Path, name: str = "starter", **overrides: Any) -> Path:
    bundle = root / name
    bundle.mkdir(parents=True)
    theme = json.loads(DEFAULT_THEME_PATH.read_text(encoding="utf-8"))
    theme["metadata"]["identifier"] = f"{name}-theme"
    (bundle / "theme.json").write_text(json.dumps(theme), encoding="utf-8")
    _write_tree(bundle / "layouts" / "main.json", layout=True)
    _write_tree(bundle / "pages" / "home.json")
    manifest = _manifest(**{"identifier": name, **overrides})
    (bundle / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    return bundle


@pytest.fixture
def seed_dir(tmp_path: Path, settings: SettingsWrapper) -> Path:
    settings.MCMS_SEED_DIRS = [tmp_path]
    return tmp_path


# --- Discovery and manifests -------------------------------------------------


def test_bundles_are_discovered(seed_dir: Path) -> None:
    _make_bundle(seed_dir)

    bundle = get_bundle("starter")

    assert "starter" in discover_bundles()
    assert bundle.theme is not None
    assert [layout.identifier for layout in bundle.layouts] == ["main"]
    assert bundle.pages[0].publish is True


def test_unknown_bundle_lists_the_available_ones(seed_dir: Path) -> None:
    _make_bundle(seed_dir)

    with pytest.raises(SeedError, match=r"Available: .*\bstarter\b"):
        get_bundle("missing")


def test_duplicate_identifiers_are_refused(seed_dir: Path, tmp_path: Path) -> None:
    _make_bundle(seed_dir, "one")
    other = _make_bundle(seed_dir, "two")
    manifest = json.loads((other / "manifest.json").read_text())
    manifest["identifier"] = "one"
    (other / "manifest.json").write_text(json.dumps(manifest))

    with pytest.raises(SeedError, match="Two seed bundles"):
        discover_bundles()


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"identifier": ""}, "identifier"),
        ({"layouts": "main"}, "list of objects"),
        (
            {"pages": [{**_manifest()["pages"][0], "file": "../outside.json"}]},
            "stay inside",
        ),
        (
            {"pages": [{**_manifest()["pages"][0], "file": "pages/none.json"}]},
            "does not exist",
        ),
    ],
)
def test_malformed_manifests_are_refused(
    tmp_path: Path, change: dict[str, Any], message: str
) -> None:
    bundle = _make_bundle(tmp_path, **change)

    with pytest.raises(SeedError, match=message):
        read_bundle(bundle)


def test_invalid_json_is_reported(tmp_path: Path) -> None:
    bundle = _make_bundle(tmp_path)
    (bundle / "manifest.json").write_text("{not json")

    with pytest.raises(SeedError, match="not valid JSON"):
        read_bundle(bundle)


# --- Loading ----------------------------------------------------------------


@pytest.mark.django_db
def test_loading_creates_theme_layout_and_published_page(tmp_path: Path) -> None:
    bundle = read_bundle(_make_bundle(tmp_path))

    report = load_bundle(get_runtime(), bundle, site_id=1)

    assert ThemeModel.objects.filter(identifier="starter-theme").exists()
    assert LayoutModel.objects.filter(identifier="main", site_id=1).exists()
    page = PageRepository().get_by_path(
        path="/home/", status=PageStatus.PUBLISHED, site_id=1
    )
    assert page.layout == "main"
    assert len(report.created) == 3
    assert report.skipped == []


@pytest.mark.django_db
def test_loading_twice_skips_what_exists(tmp_path: Path) -> None:
    bundle = read_bundle(_make_bundle(tmp_path))
    load_bundle(get_runtime(), bundle, site_id=1)

    report = load_bundle(get_runtime(), bundle, site_id=1)

    assert report.created == []
    assert len(report.skipped) == 3
    assert PageModel.objects.count() == 1


@pytest.mark.django_db
def test_activate_theme_sets_the_sites_theme(tmp_path: Path) -> None:
    bundle = read_bundle(_make_bundle(tmp_path))

    load_bundle(get_runtime(), bundle, site_id=1, activate_theme=True)

    settings_row = SiteSettings.objects.get(site_id=1)
    assert settings_row.theme is not None
    assert settings_row.theme.identifier == "starter-theme"
    assert get_runtime().active_theme(1).identifier == "starter-theme"


@pytest.mark.django_db
def test_a_failing_bundle_saves_nothing(tmp_path: Path) -> None:
    page = {**_manifest()["pages"][0], "layout": "no-such-layout"}
    bundle = read_bundle(_make_bundle(tmp_path, pages=[page]))

    with pytest.raises(SeedError, match="no-such-layout"):
        load_bundle(get_runtime(), bundle, site_id=1)

    assert not ThemeModel.objects.filter(identifier="starter-theme").exists()
    assert not LayoutModel.objects.exists()


@pytest.mark.django_db
def test_a_layout_without_a_content_node_is_a_seed_error(tmp_path: Path) -> None:
    root = _make_bundle(tmp_path)
    _write_tree(root / "layouts" / "main.json")  # no content node
    bundle = read_bundle(root)

    with pytest.raises(SeedError, match="layouts/main.json.*page content node"):
        load_bundle(get_runtime(), bundle, site_id=1)
    assert not LayoutModel.objects.exists()


@pytest.mark.django_db
def test_a_path_used_by_another_page_is_reported(tmp_path: Path) -> None:
    first = read_bundle(_make_bundle(tmp_path, "first"))
    load_bundle(get_runtime(), first, site_id=1)
    page = {**_manifest()["pages"][0], "identifier": "other-home"}
    second = read_bundle(_make_bundle(tmp_path, "second", pages=[page]))

    with pytest.raises(SeedError, match="already uses the path"):
        load_bundle(get_runtime(), second, site_id=1)


# --- Command ----------------------------------------------------------------


@pytest.mark.django_db
def test_command_lists_and_loads_bundles(seed_dir: Path) -> None:
    _make_bundle(seed_dir)
    Site.objects.create(domain="b.example.com", name="Site B")
    out = StringIO()

    call_command("mcms_seed", "list", stdout=out)
    call_command("mcms_seed", "load", "starter", "--site", "b.example.com", stdout=out)

    assert "starter" in out.getvalue()
    assert PageModel.objects.filter(site__domain="b.example.com").count() == 1


@pytest.mark.django_db
def test_command_reports_problems_as_command_errors(seed_dir: Path) -> None:
    with pytest.raises(CommandError, match="No seed bundle"):
        call_command("mcms_seed", "load", "missing", stdout=StringIO())


def test_the_demo_bundles_are_valid() -> None:
    demo_seeds = Path(__file__).resolve().parents[2] / "mcms-demo" / "seeds"
    identifiers = {read_bundle(folder).identifier for folder in demo_seeds.iterdir()}

    assert identifiers == {"demo", "minimal", "blog", "tech"}


def test_the_built_in_bundle_folder_is_searched_first(
    settings: SettingsWrapper,
) -> None:
    from mcms.seeds.bundle import BUILTIN_BUNDLES_DIR, seed_directories

    settings.MCMS_SEED_DIRS = ["/elsewhere"]

    assert seed_directories() == [BUILTIN_BUNDLES_DIR, Path("/elsewhere")]


def test_the_baseline_bundles_are_built_in() -> None:
    """The six baseline themes ship with MCMS (M4c)."""
    from mcms.seeds.bundle import BUILTIN_BUNDLES_DIR

    identifiers = {
        read_bundle(folder).identifier for folder in BUILTIN_BUNDLES_DIR.iterdir()
    }

    assert identifiers == {
        f"baseline-{name}"
        for name in (
            "business",
            "editorial",
            "portfolio",
            "product",
            "community",
            "minimal",
        )
    }
