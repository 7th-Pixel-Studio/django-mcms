"""The theme store: index, installing beside, starters, export (M14)."""

from __future__ import annotations

import json
from io import StringIO
from pathlib import Path
from typing import Any

import pytest
from django.core.management import CommandError, call_command

from mcms.design.models.theme import ThemeModel
from mcms.layouts.models.layout import LayoutModel
from mcms.pages.enums import PageStatus
from mcms.pages.models.pages import PageModel
from mcms.pages.page import Page
from mcms.plugins import requirements
from mcms.plugins.exceptions import PluginStoreError
from mcms.plugins.store import StoreIndex as PluginStoreIndex
from mcms.plugins.store import StorePlugin
from mcms.plugins.store import StoreRelease as PluginStoreRelease
from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree
from mcms.runtime import get_runtime
from mcms.sections.repository import SectionRepository
from mcms.sites.models import SiteSettings
from mcms.templates.providers import provided_templates
from mcms.themestore import manager
from mcms.themestore.editor_templates import theme_templates
from mcms.themestore.exceptions import PluginsNeededError, ThemeStoreError
from mcms.themestore.export import export_package
from mcms.themestore.manager import PluginStatus
from mcms.themestore.models import StoreThemeModel
from mcms.themestore.package import check_package, read_folder
from mcms.themestore.store import ThemeStoreClient, parse_index
from tests.themestore.conftest import manifest, page_tree, write_package, zip_folder

COMMIT = "c" * 40


def _entry(digest: str, version: str = "1.0.0", **release: Any) -> dict[str, Any]:
    return {
        "identifier": "business",
        "name": "Business",
        "description": "Clear and trustworthy.",
        "author": "7th Pixel Studio",
        "releases": [
            {
                "version": version,
                "repository": "7th-Pixel-Studio/mcms-theme-business",
                "commit": COMMIT,
                "path": "",
                "sha256": digest,
                **release,
            }
        ],
    }


class FakeStore:
    """Serves an index and one archive, recording what was fetched."""

    def __init__(self, index: dict[str, Any], archive: bytes) -> None:
        self.index = index
        self.archive = archive
        self.fetched: list[str] = []

    def __call__(self, url: str, timeout: float, max_bytes: int) -> bytes:
        self.fetched.append(url)
        if url.endswith("index.json"):
            return json.dumps(self.index).encode()
        if url.startswith("https://codeload.github.com/"):
            return self.archive
        raise PluginStoreError(f"unexpected URL {url}")


def _store(
    tmp_path: Path, version: str = "1.0.0", digest: str | None = None
) -> FakeStore:
    folder = write_package(
        tmp_path / f"pkg-{version}", manifest_data=manifest(version=version)
    )
    real = check_package(read_folder(folder)).digest
    index = {"format": 1, "themes": [_entry(digest or real, version)]}
    return FakeStore(index, zip_folder(folder))


def _client(store: FakeStore) -> ThemeStoreClient:
    return ThemeStoreClient("https://store.test/index.json", fetcher=store)


# --- The index ----------------------------------------------------------------------------


def test_parse_an_index() -> None:
    index = parse_index({"format": 1, "themes": [_entry("a" * 64)]})

    theme = index.get("business")
    assert theme is not None
    assert theme.latest.archive_url == (
        f"https://codeload.github.com/7th-Pixel-Studio/mcms-theme-business/zip/{COMMIT}"
    )
    assert theme.preview_url() == (
        "https://7th-pixel-studio.github.io/mcms-theme-store/previews/business/1.0.0/"
    )
    assert str(theme.screenshot_url("phone")).endswith("/business/1.0.0/phone.png")


@pytest.mark.parametrize(
    "broken",
    [
        {"format": 2, "themes": []},
        {"format": 1},
        {"format": 1, "themes": [_entry("short")]},
        {"format": 1, "themes": [_entry("a" * 64, commit="main")]},
        {"format": 1, "themes": [_entry("a" * 64, requires_mcms="0.4")]},
    ],
)
def test_invalid_indexes_are_refused(broken: dict[str, Any]) -> None:
    with pytest.raises(ThemeStoreError):
        parse_index(broken)


# --- Installing ---------------------------------------------------------------------------


@pytest.mark.django_db
def test_install_from_the_store(tmp_path: Path) -> None:
    store = _store(tmp_path)

    record = manager.install_from_store("business", client=_client(store))

    assert record.theme.identifier == "business"
    assert (record.version, record.commit) == ("1.0.0", COMMIT)
    assert ThemeModel.objects.get(identifier="business").version == "1.0.0"
    assert record.package["pages"][0]["path"] == "/"


@pytest.mark.django_db
def test_a_changed_download_is_refused(tmp_path: Path) -> None:
    store = _store(tmp_path, digest="0" * 64)

    with pytest.raises(ThemeStoreError, match="not the ones that were reviewed"):
        manager.install_from_store("business", client=_client(store))
    assert not ThemeModel.objects.filter(identifier="business").exists()


@pytest.mark.django_db
def test_a_newer_version_is_installed_beside(tmp_path: Path) -> None:
    manager.install_from_store("business", client=_client(_store(tmp_path)))

    newer = manager.install_from_store(
        "business", client=_client(_store(tmp_path, version="1.1.0"))
    )

    assert newer.theme.identifier == "business-1-1-0"
    assert newer.theme.name == "Business 1.1.0"
    assert ThemeModel.objects.filter(identifier="business").exists()
    with pytest.raises(ThemeStoreError, match="installed already"):
        manager.install_from_store(
            "business", client=_client(_store(tmp_path, "1.1.0"))
        )


@pytest.mark.django_db
def test_a_local_theme_with_the_same_identifier_is_kept(tmp_path: Path) -> None:
    package = check_package(read_folder(write_package(tmp_path / "pkg")))
    manager.install_package(package)
    ThemeModel.objects.filter(identifier="business").update(name="My edited Business")
    StoreThemeModel.objects.all().delete()

    record = manager.install_package(package)

    assert record.theme.identifier == "business-1-0-0"
    assert ThemeModel.objects.get(identifier="business").name == "My edited Business"


@pytest.mark.django_db
def test_a_release_for_another_mcms_is_not_downloaded(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(requirements, "__version__", "0.3.0")
    store = _store(tmp_path)
    store.index["themes"][0]["releases"][0]["requires_mcms"] = ">=9.0.0"

    with pytest.raises(ThemeStoreError, match="needs MCMS >=9.0.0"):
        manager.install_from_store("business", client=_client(store))
    assert not any("codeload" in url for url in store.fetched)


# --- Starters -----------------------------------------------------------------------------


def _install(tmp_path: Path) -> StoreThemeModel:
    return manager.install_package(
        check_package(read_folder(write_package(tmp_path / "pkg")))
    )


def _existing_page(identifier: str, path: str) -> None:
    tree = RenderTree(root=RenderNode("container"))
    get_runtime().page_repository.create(
        page=Page(
            identifier=identifier,
            title=identifier.title(),
            slug=identifier,
            path=path,
            render_tree=tree,
            status=PageStatus.DRAFT,
            metadata={},
            site_id=1,
        )
    )


@pytest.mark.django_db
def test_a_starter_never_overwrites(tmp_path: Path) -> None:
    record = _install(tmp_path)
    _existing_page("home", "/")
    get_runtime().layout_manager.create_new("Mine", "main", site_id=1)

    plan = manager.plan_starter(record, 1)

    assert [item.identifier for item in plan.layouts] == ["main-2"]
    assert [(item.identifier, item.path) for item in plan.pages] == [
        ("home-2", "/home/"),
        ("about", "/about/"),
    ]
    assert plan.pages[0].layout == "main-2"

    added = manager.load_starter(record, 1, use_theme=True)

    assert "page '/home/' (draft)" in added
    assert PageModel.objects.get(site_id=1, path="/").identifier == "home"
    assert LayoutModel.objects.get(site_id=1, identifier="main").name == "Mine"
    assert SiteSettings.objects.get(site_id=1).theme == record.theme


@pytest.mark.django_db
def test_a_starter_can_publish(tmp_path: Path) -> None:
    record = _install(tmp_path)

    added = manager.load_starter(record, 1, publish=True)

    assert "page '/' (published)" in added
    page = get_runtime().page_repository.get_by_path(
        path="/about/", status=PageStatus.PUBLISHED, site_id=1
    )
    assert page.layout == "main"


# --- Export -------------------------------------------------------------------------------


@pytest.mark.django_db
def test_export_installs_again(tmp_path: Path) -> None:
    record = _install(tmp_path)
    manager.load_starter(record, 1, publish=True)

    result = export_package(
        "business",
        version="2.0.0",
        package_identifier="business-two",
        author="7th Pixel Studio",
        requires_mcms=">=0.3.0",
        site_id=1,
        pages=["home", "about"],
    )

    assert result.problems == []
    assert result.package is not None
    assert [page.path for page in result.package.pages] == ["/", "/about/"]
    assert [layout.identifier for layout in result.package.layouts] == ["main"]
    assert manager.install_package(result.package).theme.identifier == "business-two"


# --- The command --------------------------------------------------------------------------


def test_check_package_prints_the_digest(tmp_path: Path) -> None:
    folder = write_package(tmp_path / "pkg")
    out = StringIO()

    call_command("mcms_theme", "check-package", str(folder), stdout=out)

    digest = check_package(read_folder(folder)).digest
    assert f"sha256: {digest}" in out.getvalue()


def test_check_package_reports_problems(tmp_path: Path) -> None:
    folder = write_package(tmp_path / "pkg", extra={"notes.txt": "x"})

    with pytest.raises(CommandError, match="notes.txt"):
        call_command("mcms_theme", "check-package", str(folder), stdout=StringIO())


@pytest.mark.django_db
def test_starter_dry_run_changes_nothing(tmp_path: Path) -> None:
    folder = write_package(tmp_path / "pkg")
    call_command("mcms_theme", "install-package", str(folder), stdout=StringIO())
    out = StringIO()

    call_command(
        "mcms_theme",
        "starter",
        "business@1.0.0",
        "--site",
        "1",
        "--dry-run",
        stdout=out,
    )

    assert "page 'About' /about/" in out.getvalue()
    assert not PageModel.objects.exists()


# --- Plugins, shared sections and templates (M14c) ----------------------------------------


def _plugin_store() -> PluginStoreIndex:
    release = PluginStoreRelease(
        version="1.2.0", repository="a/slider", commit=COMMIT, sha256="d" * 64
    )
    return PluginStoreIndex(
        plugins=(
            StorePlugin(
                identifier="slider",
                name="Slider",
                description="Slides.",
                author="7th Pixel Studio",
                releases=(release,),
            ),
        )
    )


def _with_slider(tmp_path: Path, requires: str = ">=1.0.0") -> Any:
    folder = write_package(
        tmp_path / "pkg",
        manifest_data=manifest(
            plugins=[{"identifier": "slider", "requires": requires}]
        ),
        pages={
            "about": page_tree(
                RenderNode("paragraph", {"content": "x", "plugin": "slider"})
            )
        },
    )
    return check_package(read_folder(folder))


@pytest.mark.django_db
def test_a_missing_plugin_is_offered_not_installed(
    tmp_path: Path, settings: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings.MCMS_PLUGINS_ROOT = tmp_path / "plugins"
    plugin_manager = get_runtime().plugin_manager
    monkeypatch.setattr(plugin_manager, "store_index", lambda **_: _plugin_store())
    package = _with_slider(tmp_path)

    with pytest.raises(PluginsNeededError) as raised:
        manager.install_package(package)

    needs = raised.value.needs
    assert [(need.identifier, need.status, need.version) for need in needs] == [  # type: ignore[attr-defined]
        ("slider", PluginStatus.INSTALL, "1.2.0")
    ]
    assert not StoreThemeModel.objects.exists()


@pytest.mark.django_db
def test_with_plugins_installs_them_first(
    tmp_path: Path, settings: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings.MCMS_PLUGINS_ROOT = tmp_path / "plugins"
    plugin_manager = get_runtime().plugin_manager
    done: list[str] = []
    monkeypatch.setattr(plugin_manager, "store_index", lambda **_: _plugin_store())
    monkeypatch.setattr(
        plugin_manager,
        "install_from_store",
        lambda identifier, **options: done.append(
            f"install {identifier} {options['version']}"
        ),
    )
    monkeypatch.setattr(
        plugin_manager, "activate", lambda identifier: done.append(f"on {identifier}")
    )

    record = manager.install_package(_with_slider(tmp_path), with_plugins=True)

    assert done == ["install slider 1.2.0", "on slider"]
    assert record.package["plugins"][0]["identifier"] == "slider"


@pytest.mark.django_db
def test_a_plugin_that_cannot_be_provided_stops_the_install(
    tmp_path: Path, settings: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings.MCMS_PLUGINS_ROOT = tmp_path / "plugins"
    plugin_manager = get_runtime().plugin_manager
    monkeypatch.setattr(plugin_manager, "store_index", lambda **_: _plugin_store())

    with pytest.raises(ThemeStoreError, match="cannot be provided"):
        manager.install_package(_with_slider(tmp_path, ">=2.0.0"), with_plugins=True)
    assert not StoreThemeModel.objects.exists()


@pytest.mark.django_db
def test_without_a_plugins_folder_store_plugins_cannot_be_provided(
    tmp_path: Path, settings: Any
) -> None:
    settings.MCMS_PLUGINS_ROOT = None

    with pytest.raises(ThemeStoreError, match="MCMS_PLUGINS_ROOT"):
        manager.install_package(_with_slider(tmp_path), with_plugins=True)


def _with_section(tmp_path: Path) -> StoreThemeModel:
    folder = write_package(
        tmp_path / "pkg",
        manifest_data=manifest(
            sections=[
                {
                    "identifier": "newsletter",
                    "name": "Newsletter",
                    "file": "sections/newsletter.json",
                }
            ],
            templates=[
                {
                    "identifier": "split-hero",
                    "name": "Split hero",
                    "kind": "section",
                    "file": "templates/split-hero.json",
                }
            ],
        ),
        pages={
            "about": page_tree(RenderNode("shared_section", {"section": "newsletter"}))
        },
        extra={
            "sections/newsletter.json": json.dumps(page_tree()),
            "templates/split-hero.json": json.dumps(page_tree()),
        },
    )
    return manager.install_package(check_package(read_folder(folder)))


@pytest.mark.django_db
def test_a_starter_adds_published_shared_sections(tmp_path: Path) -> None:
    record = _with_section(tmp_path)

    added = manager.load_starter(record, 1, publish=True)

    assert "shared section 'newsletter'" in added
    section = SectionRepository().get(1, "newsletter")
    assert section is not None and section.published_tree is not None


@pytest.mark.django_db
def test_a_taken_section_name_is_renamed_in_the_pages(tmp_path: Path) -> None:
    record = _with_section(tmp_path)
    SectionRepository().create(site_id=1, identifier="newsletter", name="Mine")

    plan = manager.plan_starter(record, 1)
    manager.load_starter(record, 1)

    assert [item.identifier for item in plan.sections] == ["newsletter-2"]
    assert SectionRepository().get(1, "newsletter").name == "Mine"  # type: ignore[union-attr]
    about = PageModel.objects.get(site_id=1, identifier="about")
    page = get_runtime().page_repository.get_by_id(page_id=about.pk, status=None)
    placed = [
        node.values.get("section")
        for node in page.render_tree.nodes.values()
        if node.component_id == "shared_section"
    ]
    assert placed == ["newsletter-2"]


@pytest.mark.django_db
def test_the_site_s_theme_offers_its_templates(tmp_path: Path) -> None:
    record = _with_section(tmp_path)
    assert theme_templates(1) == {}

    manager.load_starter(record, 1, use_theme=True)

    templates = theme_templates(1)
    assert list(templates) == ["theme:business/split-hero"]
    assert templates["theme:business/split-hero"].source == "Business theme"
    assert "theme:business/split-hero" in provided_templates(1)
