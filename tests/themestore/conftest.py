"""Helpers: build theme packages in a temporary folder."""

from __future__ import annotations

import io
import json
import zipfile
from pathlib import Path
from typing import Any

from mcms.render.node import RenderNode
from mcms.render.serialization import RenderTreeSerializer
from mcms.render.tree import RenderTree

BASELINE = (
    Path(__file__).resolve().parents[2]
    / "src"
    / "mcms"
    / "seeds"
    / "bundles"
    / "baseline-business"
    / "theme.json"
)

UNSPLASH = "https://images.unsplash.com/photo-1500000000000-abcdef"


def theme_data(identifier: str = "business") -> dict[str, Any]:
    """A valid theme (the Business baseline) under ``identifier``."""
    data: dict[str, Any] = json.loads(BASELINE.read_text("utf-8"))
    data["metadata"]["identifier"] = identifier
    data["metadata"]["name"] = "Business"
    return data


def layout_tree() -> dict[str, Any]:
    """A layout: a header and the page's content."""
    tree = RenderTree(root=RenderNode("container"))
    tree.add_child(tree.root_id, RenderNode("paragraph", {"content": "Header"}))
    tree.add_child(tree.root_id, RenderNode("empty", {"layout-content": True}))
    return RenderTreeSerializer().serialize(tree)


def page_tree(*nodes: RenderNode) -> dict[str, Any]:
    """A page holding ``nodes`` (a heading when none)."""
    tree = RenderTree(root=RenderNode("container"))
    for node in nodes or (RenderNode("heading", {"content": "Welcome", "level": 1}),):
        tree.add_child(tree.root_id, node)
    return RenderTreeSerializer().serialize(tree)


def manifest(**changes: Any) -> dict[str, Any]:
    """A valid manifest: one layout, two pages."""
    data: dict[str, Any] = {
        "mcms_theme_package": 1,
        "identifier": "business",
        "name": "Business",
        "version": "1.0.0",
        "description": "Clear and trustworthy.",
        "author": "7th Pixel Studio",
        "requires_mcms": ">=0.3.0",
        "theme": "theme.json",
        "layouts": [
            {"identifier": "main", "name": "Main", "file": "layouts/main.json"}
        ],
        "pages": [
            {
                "identifier": "home",
                "title": "Home",
                "slug": "home",
                "path": "/",
                "layout": "main",
                "file": "pages/home.json",
            },
            {
                "identifier": "about",
                "title": "About",
                "slug": "about",
                "path": "/about/",
                "layout": "main",
                "file": "pages/about.json",
            },
        ],
    }
    data.update(changes)
    return data


def write_package(
    root: Path,
    *,
    manifest_data: dict[str, Any] | None = None,
    pages: dict[str, dict[str, Any]] | None = None,
    extra: dict[str, str] | None = None,
    theme: dict[str, Any] | None = None,
) -> Path:
    """Write a package folder; return it."""
    root.mkdir(parents=True, exist_ok=True)
    data = manifest_data or manifest()
    (root / "manifest.json").write_text(json.dumps(data), "utf-8")
    (root / "theme.json").write_text(
        json.dumps(theme or theme_data(data["identifier"])), "utf-8"
    )
    (root / "layouts").mkdir(exist_ok=True)
    (root / "layouts" / "main.json").write_text(json.dumps(layout_tree()), "utf-8")
    (root / "pages").mkdir(exist_ok=True)
    trees = {"home": page_tree(), "about": page_tree(), **(pages or {})}
    for name, tree in trees.items():
        (root / "pages" / f"{name}.json").write_text(json.dumps(tree), "utf-8")
    (root / "README.md").write_text("# Business\n", "utf-8")
    for relative, text in (extra or {}).items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, "utf-8")
    return root


def zip_folder(folder: Path, top: str = "repo-abc") -> bytes:
    """Zip a folder the way GitHub does (inside one top folder)."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(folder.rglob("*")):
            if path.is_file():
                archive.write(path, f"{top}/{path.relative_to(folder).as_posix()}")
    return buffer.getvalue()
