#!/usr/bin/env python3
"""
Put a documentation build into the GitHub Pages site (the ``gh-pages`` branch).

Used by ``.github/workflows/docs.yml``::

    python scripts/publish_docs.py --build docs/_build/html --site site --version 0.2.0

The site keeps every version in its own folder::

    site/
      .nojekyll         GitHub Pages serves folders starting with _ (_static)
      index.html        sends visitors to latest/ (or dev/ before a release)
      switcher.json     the versions, for the version menu on every page
      latest/           a copy of the newest release
      dev/              the main branch
      0.2.0/  0.3.0/ …  each release

A version's folder is replaced by the new build; the others are kept.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path

#: Where the site is published.
SITE_URL = "https://7th-pixel-studio.github.io/django-mcms"

#: A release folder: 0.2.0, or a pre-release such as 0.2.0rc1.
RELEASE = re.compile(r"(\d+)\.(\d+)\.(\d+)((?:a|b|rc)\d+)?")

#: Folders that are not versions.
RESERVED = frozenset({"latest", ".git"})


def version_key(name: str) -> tuple[int, int, int, int, str]:
    """Sort key of a release name: by number; a pre-release before its release."""
    match = RELEASE.fullmatch(name)
    if match is None:
        raise ValueError(f"{name!r} is not a release version")
    major, minor, patch, pre = match.groups()
    return (int(major), int(minor), int(patch), 0 if pre else 1, pre or "")


def is_release(name: str) -> bool:
    """Whether ``name`` names a release (pre-releases included)."""
    return RELEASE.fullmatch(name) is not None


def is_final(name: str) -> bool:
    """Whether ``name`` is a final release (not a pre-release)."""
    match = RELEASE.fullmatch(name)
    return match is not None and match.group(4) is None


def versions_in(site: Path) -> list[str]:
    """The release folders of ``site``, newest first."""
    names = [
        path.name
        for path in site.iterdir()
        if path.is_dir() and path.name not in RESERVED and is_release(path.name)
    ]
    return sorted(names, key=version_key, reverse=True)


def switcher(site: Path, base_url: str = SITE_URL) -> list[dict[str, object]]:
    """
    The version menu's entries: ``dev`` first, then the releases, newest first.

    The newest final release is named "(latest)" and preferred: older
    versions show a banner pointing to it.
    """
    releases = versions_in(site)
    latest = next((name for name in releases if is_final(name)), None)
    entries: list[dict[str, object]] = []
    if (site / "dev").is_dir():
        entries.append(
            {"name": "dev (main)", "version": "dev", "url": f"{base_url}/dev/"}
        )
    for name in releases:
        entry: dict[str, object] = {
            "name": f"{name} (latest)" if name == latest else name,
            "version": name,
            "url": f"{base_url}/{name}/",
        }
        if name == latest:
            entry["preferred"] = True
        entries.append(entry)
    return entries


def redirect_page(target: str) -> str:
    """A page that sends visitors to ``target`` (a path relative to the site)."""
    return (
        "<!DOCTYPE html>\n"
        '<html lang="en"><head><meta charset="utf-8">\n'
        f'<meta http-equiv="refresh" content="0; url={target}">\n'
        f'<link rel="canonical" href="{target}">\n'
        "<title>django-mcms documentation</title></head>\n"
        f'<body><p><a href="{target}">django-mcms documentation</a></p></body></html>\n'
    )


def publish(build: Path, site: Path, version: str, base_url: str = SITE_URL) -> None:
    """
    Put ``build`` into ``site`` as ``version`` (a release or ``dev``), then
    rewrite ``latest/``, ``switcher.json``, ``index.html`` and ``.nojekyll``.
    """
    if version != "dev" and not is_release(version):
        raise ValueError(f"Version {version!r} is neither 'dev' nor a release")
    if not (build / "index.html").is_file():
        raise ValueError(f"{build} is not a documentation build (no index.html)")
    site.mkdir(parents=True, exist_ok=True)
    target = site / version
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(build, target)

    latest = next((name for name in versions_in(site) if is_final(name)), None)
    if latest is not None:
        if (site / "latest").exists():
            shutil.rmtree(site / "latest")
        shutil.copytree(site / latest, site / "latest")
    (site / "switcher.json").write_text(
        json.dumps(switcher(site, base_url), indent=2) + "\n", encoding="utf-8"
    )
    home = "latest/" if latest is not None else f"{version}/"
    (site / "index.html").write_text(redirect_page(home), encoding="utf-8")
    (site / ".nojekyll").write_text("", encoding="utf-8")


def main() -> int:
    """Publish one build; see the module's docstring."""
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--build", type=Path, required=True, help="The HTML build.")
    parser.add_argument("--site", type=Path, required=True, help="The gh-pages folder.")
    parser.add_argument("--version", required=True, help="dev, or a release: 0.2.0.")
    arguments = parser.parse_args()
    publish(arguments.build, arguments.site, arguments.version)
    print(f"Published {arguments.version} into {arguments.site}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
