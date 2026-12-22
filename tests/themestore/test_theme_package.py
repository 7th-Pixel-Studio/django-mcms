"""Theme packages: reading folders and ZIPs, and the store's rules (M14)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from mcms.render.node import RenderNode
from mcms.themestore.exceptions import ThemePackageError
from mcms.themestore.package import check_package, package_digest, read_folder, read_zip
from tests.themestore.conftest import (
    UNSPLASH,
    manifest,
    page_tree,
    write_package,
    zip_folder,
)

CREDIT = {
    "image": UNSPLASH,
    "photographer": "Jane Doe",
    "photographer_url": "https://unsplash.com/@janedoe",
    "photo_url": "https://unsplash.com/photos/abc123",
}


def _check(folder: Path) -> object:
    return check_package(read_folder(folder))


def test_a_valid_package(tmp_path: Path) -> None:
    package = check_package(read_folder(write_package(tmp_path / "pkg")))

    assert (package.identifier, package.version) == ("business", "1.0.0")
    assert [page.path for page in package.pages] == ["/", "/about/"]
    assert package.layouts[0].identifier == "main"
    assert package.files == 6
    assert len(package.digest) == 64


def test_the_digest_does_not_depend_on_zipping(tmp_path: Path) -> None:
    folder = write_package(tmp_path / "pkg")
    (folder / ".git").mkdir()
    (folder / ".git" / "config").write_text("[core]")

    from_folder = read_folder(folder)
    from_zip = read_zip(zip_folder(folder))

    assert ".git/config" not in from_folder
    assert from_folder == from_zip
    assert package_digest(from_folder) == check_package(from_zip).digest


def test_a_package_in_a_folder_of_its_repository(tmp_path: Path) -> None:
    repository = tmp_path / "repo"
    write_package(repository / "theme")
    (repository / "README.md").write_text("The repository")

    with pytest.raises(ThemePackageError, match="--path theme"):
        read_folder(repository)
    assert check_package(read_folder(repository, "theme")).identifier == "business"
    assert (
        check_package(read_zip(zip_folder(repository), "theme")).identifier
        == "business"
    )


def test_undeclared_files_are_refused(tmp_path: Path) -> None:
    folder = write_package(tmp_path / "pkg", extra={"script.js": "alert(1)"})

    with pytest.raises(ThemePackageError, match="'script.js' is not listed"):
        _check(folder)


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"mcms_theme_package": 2}, "mcms_theme_package"),
        ({"version": "1.0"}, "MAJOR.MINOR.PATCH"),
        ({"identifier": "Business"}, "lowercase"),
        ({"requires_mcms": "0.4"}, "requires_mcms"),
        ({"pages": []}, "at least one page"),
        ({"surprise": True}, "unknown key"),
    ],
)
def test_manifest_problems(
    tmp_path: Path, changes: dict[str, object], message: str
) -> None:
    folder = write_package(tmp_path / "pkg", manifest_data=manifest(**changes))

    with pytest.raises(ThemePackageError, match=message):
        _check(folder)


def test_the_theme_must_have_the_packages_identifier(tmp_path: Path) -> None:
    from tests.themestore.conftest import theme_data

    folder = write_package(tmp_path / "pkg", theme=theme_data("other"))

    with pytest.raises(ThemePackageError, match="must be the package's"):
        _check(folder)


def test_a_page_with_parameters_is_refused(tmp_path: Path) -> None:
    pages = manifest()["pages"]
    pages[1] = {**pages[1], "path": "/blog/<slug>/"}
    folder = write_package(tmp_path / "pkg", manifest_data=manifest(pages=pages))

    with pytest.raises(ThemePackageError, match="no parameters"):
        _check(folder)


def test_plugin_hooks_need_a_listed_plugin(tmp_path: Path) -> None:
    folder = write_package(
        tmp_path / "pkg",
        pages={
            "about": page_tree(
                RenderNode("paragraph", {"content": "x", "plugin": "slider"})
            )
        },
    )

    with pytest.raises(ThemePackageError, match="list it in the manifest"):
        _check(folder)


def test_listed_plugins(tmp_path: Path) -> None:
    folder = write_package(
        tmp_path / "pkg",
        manifest_data=manifest(
            plugins=[{"identifier": "slider", "requires": ">=1.0.0"}]
        ),
        pages={
            "about": page_tree(
                RenderNode("paragraph", {"content": "x", "plugin": "slider:slide"})
            )
        },
    )

    package = check_package(read_folder(folder))

    assert [
        (item.identifier, item.requires, item.bundled) for item in package.plugins
    ] == [("slider", ">=1.0.0", False)]
    assert package.to_data()["plugins"][0]["identifier"] == "slider"


@pytest.mark.parametrize(
    ("plugins", "message"),
    [
        ([{"identifier": "Slider"}], "not valid"),
        ([{"identifier": "slider"}, {"identifier": "slider"}], "listed twice"),
        ([{"identifier": "slider", "requires": "1.0"}], "comparisons"),
        ([{"identifier": "slider", "version": "1.0.0"}], "unknown key"),
    ],
)
def test_invalid_plugin_lists(
    tmp_path: Path, plugins: list[dict[str, str]], message: str
) -> None:
    folder = write_package(tmp_path / "pkg", manifest_data=manifest(plugins=plugins))

    with pytest.raises(ThemePackageError, match=message):
        _check(folder)


def _section_node(identifier: str) -> RenderNode:
    return RenderNode("shared_section", {"section": identifier})


def test_pages_place_the_package_s_shared_sections(tmp_path: Path) -> None:
    data = manifest(
        sections=[
            {
                "identifier": "newsletter",
                "name": "Newsletter",
                "file": "sections/newsletter.json",
            }
        ]
    )
    folder = write_package(
        tmp_path / "pkg",
        manifest_data=data,
        pages={"about": page_tree(_section_node("newsletter"))},
        extra={"sections/newsletter.json": json.dumps(page_tree())},
    )

    package = check_package(read_folder(folder))

    assert [item.identifier for item in package.sections] == ["newsletter"]
    assert package.to_data()["sections"][0]["name"] == "Newsletter"


def test_only_the_package_s_sections_may_be_placed(tmp_path: Path) -> None:
    folder = write_package(
        tmp_path / "pkg", pages={"about": page_tree(_section_node("footer"))}
    )

    with pytest.raises(ThemePackageError, match="not one of the package's sections"):
        _check(folder)


def test_a_section_cannot_place_a_section(tmp_path: Path) -> None:
    data = manifest(
        sections=[
            {"identifier": "outer", "name": "Outer", "file": "sections/outer.json"}
        ]
    )
    folder = write_package(
        tmp_path / "pkg",
        manifest_data=data,
        extra={"sections/outer.json": json.dumps(page_tree(_section_node("outer")))},
    )

    with pytest.raises(ThemePackageError, match="cannot place a shared section"):
        _check(folder)


def test_templates(tmp_path: Path) -> None:
    data = manifest(
        templates=[
            {
                "identifier": "split-hero",
                "name": "Split hero",
                "kind": "section",
                "description": "A heading beside a picture.",
                "file": "templates/split-hero.json",
            }
        ]
    )
    folder = write_package(
        tmp_path / "pkg",
        manifest_data=data,
        extra={"templates/split-hero.json": json.dumps(page_tree())},
    )

    package = check_package(read_folder(folder))

    assert [(item.identifier, item.kind) for item in package.templates] == [
        ("split-hero", "section")
    ]


def test_a_template_kind_must_be_offered_on_pages(tmp_path: Path) -> None:
    data = manifest(
        templates=[
            {
                "identifier": "x",
                "name": "X",
                "kind": "layout",
                "file": "templates/x.json",
            }
        ]
    )
    folder = write_package(
        tmp_path / "pkg",
        manifest_data=data,
        extra={"templates/x.json": json.dumps(page_tree())},
    )

    with pytest.raises(ThemePackageError, match="'kind' must be one of"):
        _check(folder)


def test_pictures_from_other_sites_are_refused(tmp_path: Path) -> None:
    image = RenderNode(
        "image", {"src": "https://example.com/photo.jpg", "alt": "A photo"}
    )
    folder = write_package(tmp_path / "pkg", pages={"about": page_tree(image)})

    with pytest.raises(ThemePackageError, match="data: images or Unsplash"):
        _check(folder)


def test_an_unsplash_image_needs_a_credit(tmp_path: Path) -> None:
    image = RenderNode("image", {"src": f"{UNSPLASH}?w=1200", "alt": "A photo"})
    folder = write_package(tmp_path / "pkg", pages={"about": page_tree(image)})

    with pytest.raises(ThemePackageError, match="has no credit"):
        _check(folder)


def test_the_page_must_show_the_credit(tmp_path: Path) -> None:
    image = RenderNode("image", {"src": f"{UNSPLASH}?w=1200", "alt": "A photo"})
    folder = write_package(
        tmp_path / "pkg",
        manifest_data=manifest(credits=[CREDIT]),
        pages={"about": page_tree(image)},
    )

    with pytest.raises(ThemePackageError, match="Photo by Jane Doe on Unsplash"):
        _check(folder)


def test_a_credited_and_shown_unsplash_image(tmp_path: Path) -> None:
    image = RenderNode("image", {"src": f"{UNSPLASH}?w=1200", "alt": "A photo"})
    caption = RenderNode("paragraph", {"content": "Photo by Jane Doe on Unsplash"})
    folder = write_package(
        tmp_path / "pkg",
        manifest_data=manifest(credits=[CREDIT]),
        pages={"about": page_tree(image, caption)},
    )

    package = check_package(read_folder(folder))

    assert package.credits[0].photographer == "Jane Doe"


def test_an_unused_credit_is_refused(tmp_path: Path) -> None:
    folder = write_package(tmp_path / "pkg", manifest_data=manifest(credits=[CREDIT]))

    with pytest.raises(ThemePackageError, match="no page uses"):
        _check(folder)


def test_a_layout_needs_its_content_element(tmp_path: Path) -> None:
    folder = write_package(tmp_path / "pkg")
    (folder / "layouts" / "main.json").write_text(json.dumps(page_tree()), "utf-8")

    with pytest.raises(ThemePackageError, match="marked for the page's content"):
        _check(folder)


def test_unsafe_archives_are_refused() -> None:
    import io
    import zipfile

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("../manifest.json", "{}")

    with pytest.raises(ThemePackageError, match="Unsafe path"):
        read_zip(buffer.getvalue())


def test_bundled_plugins_need_no_listing(tmp_path: Path) -> None:
    folder = write_package(
        tmp_path / "pkg",
        pages={
            "about": page_tree(
                RenderNode("paragraph", {"content": "x", "plugin": "mcms_motion"})
            )
        },
    )

    _check(folder)
