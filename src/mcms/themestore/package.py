"""
Theme packages: what a theme's repository holds, and how it is checked.

A package is a folder with a ``manifest.json`` in the seed-bundle format
(:mod:`mcms.seeds.bundle`) plus the store's own keys::

    {
      "mcms_theme_package": 1,
      "identifier": "business",
      "name": "Business",
      "version": "1.0.0",
      "description": "Clear and trustworthy.",
      "author": "7th Pixel Studio",
      "requires_mcms": ">=0.4.0",
      "theme": "theme.json",
      "layouts": [{"identifier": "main", "name": "Main", "file": "layouts/main.json"}],
      "pages": [{"identifier": "home", "title": "Home", "slug": "home", "path": "/",
                 "layout": "main", "file": "pages/home.json", "publish": true}],
      "sections": [{"identifier": "newsletter", "name": "Newsletter",
                    "file": "sections/newsletter.json"}],
      "templates": [{"identifier": "split-hero", "name": "Split hero",
                     "kind": "section", "file": "templates/split-hero.json"}],
      "plugins": [{"identifier": "pricing", "requires": ">=1.0.0"}],
      "credits": [{"image": "https://images.unsplash.com/photo-…",
                   "photographer": "Jane Doe",
                   "photographer_url": "https://unsplash.com/@janedoe",
                   "photo_url": "https://unsplash.com/photos/…"}]
    }

The pages are the theme's **sample** (the store previews them) and, with the
layouts and shared sections, its **starter**, which a site can load. The
**templates** are offered in the editor, on sites using the theme, to copy
into any page. **Plugins** are the plugins the pages and templates need:
bundled with MCMS, or from the plugin store (installed with the theme, once
a superuser agrees). A package may hold only the manifest, the files it
lists, and ``README``, ``LICENSE`` and ``CHANGELOG`` files. Because a
starter must work on any site:

* elements may use only components that ship with MCMS, and plugin hooks
  only of bundled plugins or of the plugins the manifest lists;
* nothing may read a data context or anything else that only exists on one
  site; pages and layouts may place only the package's own shared sections
  (a section or template places none);
* pictures are data: images or Unsplash images; each Unsplash image has a
  credit in the manifest, and the page, layout, section or template showing
  it names the photographer and Unsplash.

The digest is computed like a plugin's (paths and contents, sorted), so it
does not depend on how the package was zipped.
"""

from __future__ import annotations

import hashlib
import io
import json
import os
import re
import stat
import zipfile
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any, Final

from mcms.core.exceptions import MCMSError
from mcms.design.checker import IDENTIFIER, check_theme, errors
from mcms.design.transfer import FORMAT_KEY as THEME_FORMAT_KEY
from mcms.design.transfer import ThemeImportError, file_identifier, read_theme_file
from mcms.layouts.layout import MCMSLayout
from mcms.plugins.manifest import is_valid_version
from mcms.plugins.package import EXTRA_FILES, IGNORED_FILES, IGNORED_VCS
from mcms.plugins.requirements import is_valid_requirement, satisfies
from mcms.plugins.settings import BUNDLED_ROOT
from mcms.plugins.store import version_key
from mcms.render.node import RenderNode
from mcms.render.serialization import RenderTreeSerializer
from mcms.render.tree import RenderTree
from mcms.themestore.exceptions import ThemePackageError

#: Name of a package's manifest.
MANIFEST_NAME: Final[str] = "manifest.json"

#: Key and value marking a manifest as a theme package.
FORMAT_KEY: Final[str] = "mcms_theme_package"
PACKAGE_FORMAT: Final[int] = 1

#: Limits: a theme package is small (the baseline themes are under 100 KB).
MAX_FILES: Final[int] = 200
MAX_FILE_SIZE: Final[int] = 2 * 1024 * 1024
MAX_TOTAL_SIZE: Final[int] = 10 * 1024 * 1024
MAX_ARCHIVE_ENTRIES: Final[int] = 2000
MAX_COMPRESSION_RATIO: Final[int] = 200
MAX_LAYOUTS: Final[int] = 10
MAX_PAGES: Final[int] = 30
MAX_SECTIONS: Final[int] = 20
MAX_TEMPLATES: Final[int] = 40
MAX_PLUGINS: Final[int] = 20

MANIFEST_KEYS: Final[frozenset[str]] = frozenset(
    {
        FORMAT_KEY,
        "identifier",
        "name",
        "version",
        "description",
        "author",
        "homepage",
        "requires_mcms",
        "theme",
        "layouts",
        "pages",
        "sections",
        "templates",
        "plugins",
        "credits",
    }
)

#: What a template may be: kinds the page editor offers.
TEMPLATE_KINDS: Final[frozenset[str]] = frozenset({"component", "section", "page"})
#: A shared section's identifier (as :mod:`mcms.sections` requires).
SECTION_IDENTIFIER: Final[re.Pattern[str]] = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
#: A plugin's identifier (as :mod:`mcms.plugins.manifest` requires).
PLUGIN_IDENTIFIER: Final[re.Pattern[str]] = re.compile(r"^[a-z][a-z0-9_]*$")

LAYOUT_IDENTIFIER: Final[re.Pattern[str]] = re.compile(r"^[a-z0-9][a-z0-9_-]{0,99}$")
PAGE_SLUG: Final[re.Pattern[str]] = re.compile(r"^[a-z0-9][a-z0-9-]{0,99}$")
#: A starter page's path: ``/`` or ``/about/``, ``/services/design/``.
PAGE_PATH: Final[re.Pattern[str]] = re.compile(r"^/(?:[a-z0-9][a-z0-9-]*/){0,5}$")

DATA_IMAGE: Final[re.Pattern[str]] = re.compile(
    r"^data:image/(?:png|jpeg|gif|webp);base64,[A-Za-z0-9+/=\s]+$"
)
UNSPLASH_IMAGE: Final[re.Pattern[str]] = re.compile(
    r"^https://images\.unsplash\.com/[A-Za-z0-9._~%/-]+(?:\?[^\s\"'<>]*)?$"
)
UNSPLASH_PROFILE: Final[re.Pattern[str]] = re.compile(
    r"^https://unsplash\.com/@[A-Za-z0-9_.-]+/?$"
)
UNSPLASH_PHOTO: Final[re.Pattern[str]] = re.compile(
    r"^https://unsplash\.com/photos/[A-Za-z0-9_-]+/?$"
)

#: Values holding a picture or media address.
MEDIA_FIELDS: Final[frozenset[str]] = frozenset({"src", "poster", "srcset"})

#: The element placing a shared section, and the value naming it.
SHARED_SECTION: Final[str] = "shared_section"
SECTION_FIELD: Final[str] = "section"

type PackageFiles = dict[str, bytes]


# --- The checked package ------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Credit:
    """The credit of one Unsplash image."""

    image: str
    photographer: str
    photographer_url: str
    photo_url: str

    def attribution(self) -> str:
        """ "Photo by Jane Doe on Unsplash"."""
        return f"Photo by {self.photographer} on Unsplash"


@dataclass(frozen=True, slots=True)
class PackageLayout:
    """A layout of the starter."""

    identifier: str
    name: str
    tree: dict[str, Any]


@dataclass(frozen=True, slots=True)
class PackagePage:
    """A page of the sample and starter."""

    identifier: str
    title: str
    slug: str
    path: str
    tree: dict[str, Any]
    layout: str | None = None
    publish: bool = True


@dataclass(frozen=True, slots=True)
class PackageSection:
    """A shared section of the starter (placed by its pages or layouts)."""

    identifier: str
    name: str
    tree: dict[str, Any]


@dataclass(frozen=True, slots=True)
class PackageTemplate:
    """A template the editor offers on sites using the theme."""

    identifier: str
    name: str
    kind: str
    tree: dict[str, Any]
    description: str = ""


@dataclass(frozen=True, slots=True)
class PackagePlugin:
    """A plugin the package needs, and the versions it works with."""

    identifier: str
    requires: str = ""
    #: Whether it ships with MCMS (otherwise it comes from the plugin store).
    bundled: bool = False


@dataclass(frozen=True, slots=True)
class ThemePackage:
    """A checked theme package."""

    identifier: str
    name: str
    version: str
    description: str
    author: str
    theme: dict[str, Any]
    layouts: tuple[PackageLayout, ...] = ()
    pages: tuple[PackagePage, ...] = ()
    sections: tuple[PackageSection, ...] = ()
    templates: tuple[PackageTemplate, ...] = ()
    plugins: tuple[PackagePlugin, ...] = ()
    credits: tuple[Credit, ...] = ()
    requires_mcms: str = ""
    homepage: str = ""
    #: SHA-256 of the package's files (see :func:`package_digest`).
    digest: str = ""
    files: int = 0
    size: int = 0

    def to_data(self) -> dict[str, Any]:
        """The package's content as JSON data (kept with an installed theme)."""
        return {
            "identifier": self.identifier,
            "name": self.name,
            "version": self.version,
            "description": self.description,
            "author": self.author,
            "homepage": self.homepage,
            "requires_mcms": self.requires_mcms,
            "layouts": [
                {"identifier": item.identifier, "name": item.name, "tree": item.tree}
                for item in self.layouts
            ],
            "pages": [
                {
                    "identifier": item.identifier,
                    "title": item.title,
                    "slug": item.slug,
                    "path": item.path,
                    "layout": item.layout,
                    "publish": item.publish,
                    "tree": item.tree,
                }
                for item in self.pages
            ],
            "sections": [
                {"identifier": item.identifier, "name": item.name, "tree": item.tree}
                for item in self.sections
            ],
            "templates": [
                {
                    "identifier": item.identifier,
                    "name": item.name,
                    "kind": item.kind,
                    "description": item.description,
                    "tree": item.tree,
                }
                for item in self.templates
            ],
            "plugins": [
                {
                    "identifier": item.identifier,
                    "requires": item.requires,
                    "bundled": item.bundled,
                }
                for item in self.plugins
            ],
            "credits": [
                {
                    "image": item.image,
                    "photographer": item.photographer,
                    "photographer_url": item.photographer_url,
                    "photo_url": item.photo_url,
                }
                for item in self.credits
            ],
            "digest": self.digest,
        }


def starter_from_data(
    data: Mapping[str, Any],
) -> tuple[tuple[PackageLayout, ...], tuple[PackagePage, ...], tuple[Credit, ...]]:
    """Return the layouts, pages and credits kept by :meth:`ThemePackage.to_data`."""
    layouts = tuple(
        PackageLayout(str(item["identifier"]), str(item["name"]), dict(item["tree"]))
        for item in data.get("layouts", [])
    )
    pages = tuple(
        PackagePage(
            identifier=str(item["identifier"]),
            title=str(item["title"]),
            slug=str(item["slug"]),
            path=str(item["path"]),
            tree=dict(item["tree"]),
            layout=item.get("layout"),
            publish=bool(item.get("publish", True)),
        )
        for item in data.get("pages", [])
    )
    credits = tuple(Credit(**item) for item in data.get("credits", []))
    return layouts, pages, credits


def sections_from_data(data: Mapping[str, Any]) -> tuple[PackageSection, ...]:
    """Return the shared sections kept by :meth:`ThemePackage.to_data`."""
    return tuple(
        PackageSection(str(item["identifier"]), str(item["name"]), dict(item["tree"]))
        for item in data.get("sections", [])
    )


def templates_from_data(data: Mapping[str, Any]) -> tuple[PackageTemplate, ...]:
    """Return the templates kept by :meth:`ThemePackage.to_data`."""
    return tuple(
        PackageTemplate(
            identifier=str(item["identifier"]),
            name=str(item["name"]),
            kind=str(item.get("kind", "section")),
            tree=dict(item["tree"]),
            description=str(item.get("description", "")),
        )
        for item in data.get("templates", [])
    )


def plugins_from_data(data: Mapping[str, Any]) -> tuple[PackagePlugin, ...]:
    """Return the plugins kept by :meth:`ThemePackage.to_data`."""
    return tuple(
        PackagePlugin(
            identifier=str(item["identifier"]),
            requires=str(item.get("requires", "")),
            bundled=bool(item.get("bundled", False)),
        )
        for item in data.get("plugins", [])
    )


# --- Reading files ------------------------------------------------------------------------


def _ignored(parts: tuple[str, ...]) -> bool:
    """Operating-system clutter and version-control data are left out."""
    if not parts:
        return False
    return (
        parts[0] == "__MACOSX"
        or parts[-1] in IGNORED_FILES
        or any(part in IGNORED_VCS for part in parts)
    )


def _add(files: PackageFiles, relative: str, content: bytes) -> None:
    """Add a file, keeping to the limits."""
    if len(files) >= MAX_FILES:
        raise ThemePackageError(f"A theme package holds at most {MAX_FILES} files.")
    if len(content) > MAX_FILE_SIZE:
        raise ThemePackageError(
            f"'{relative}' is larger than {MAX_FILE_SIZE // (1024 * 1024)} MiB."
        )
    if sum(len(value) for value in files.values()) + len(content) > MAX_TOTAL_SIZE:
        raise ThemePackageError(
            f"The package is larger than {MAX_TOTAL_SIZE // (1024 * 1024)} MiB."
        )
    files[relative] = content


def read_folder(directory: Path, subdirectory: str = "") -> PackageFiles:
    """
    Read the package in ``directory`` (or its folder ``subdirectory``).

    Raises
    ------
    ThemePackageError
        If the folder is missing, holds a link or special file, or is too large.
    """
    root = Path(directory)
    if subdirectory:
        root = root.joinpath(*_safe_parts(subdirectory))
    if not root.is_dir() or root.is_symlink():
        raise ThemePackageError(f"{root} is not a folder.")
    files: PackageFiles = {}
    for current_root, directories, filenames in os.walk(root, followlinks=False):
        current = Path(current_root)
        directories[:] = sorted(name for name in directories if name not in IGNORED_VCS)
        for name in directories:
            if stat.S_ISLNK((current / name).lstat().st_mode):
                raise ThemePackageError(f"Symbolic links are not allowed: {name}")
        for name in sorted(filenames):
            path = current / name
            relative = path.relative_to(root).as_posix()
            if _ignored(tuple(relative.split("/"))):
                continue
            if not stat.S_ISREG(path.lstat().st_mode):
                raise ThemePackageError(f"Only regular files are allowed: {relative}")
            _add(files, relative, path.read_bytes())
    return _with_package_hint(files, root)


def _safe_parts(subdirectory: str) -> tuple[str, ...]:
    """The parts of a folder inside a package; refuses ``..`` and the like."""
    parts = tuple(part for part in subdirectory.strip("/").split("/"))
    if not parts or any(part in ("", ".", "..") or "\\" in part for part in parts):
        raise ThemePackageError(f"'{subdirectory}' is not a folder inside the package.")
    return parts


def _with_package_hint(files: PackageFiles, where: Path | str) -> PackageFiles:
    """Refuse a folder without a manifest, naming a sub-folder that has one."""
    if MANIFEST_NAME in files:
        return files
    inside = sorted(
        {
            relative.split("/")[0]
            for relative in files
            if relative.count("/") == 1 and relative.endswith(f"/{MANIFEST_NAME}")
        }
    )
    hint = (
        f" It is in the folder {inside[0]!r}: name that folder (--path {inside[0]})."
        if inside
        else ""
    )
    raise ThemePackageError(f"{where} has no {MANIFEST_NAME}.{hint}")


def read_zip(data: bytes, subdirectory: str = "") -> PackageFiles:
    """
    Read the package in a ZIP archive.

    The package is at the archive's top, or inside its single top folder (as
    in GitHub's archives); ``subdirectory`` is a folder inside that.

    Raises
    ------
    ThemePackageError
        If the archive is unsafe (paths leaving it, links, encryption, too
        large or too compressed) or holds no package.
    """
    try:
        archive = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile as error:
        raise ThemePackageError("The archive is not a valid ZIP file.") from error
    with archive:
        entries = archive.infolist()
        if len(entries) > MAX_ARCHIVE_ENTRIES:
            raise ThemePackageError("The archive holds too many entries.")
        names: dict[str, zipfile.ZipInfo] = {}
        for entry in entries:
            name = entry.filename
            if not name or "\x00" in name or "\\" in name:
                raise ThemePackageError(f"Invalid path in the archive: {name!r}")
            parts = tuple(name.rstrip("/").split("/"))
            if PurePosixPath(name).is_absolute() or any(
                part in ("", ".", "..") for part in parts
            ):
                raise ThemePackageError(f"Unsafe path in the archive: {name}")
            file_type = stat.S_IFMT(entry.external_attr >> 16)
            if file_type not in (0, stat.S_IFREG, stat.S_IFDIR):
                raise ThemePackageError(f"Links are not allowed: {name}")
            if entry.flag_bits & 0x1:
                raise ThemePackageError("Encrypted archives are not supported.")
            if entry.is_dir() or _ignored(parts):
                continue
            if entry.file_size and (
                entry.compress_size == 0
                or entry.file_size / entry.compress_size > MAX_COMPRESSION_RATIO
            ):
                raise ThemePackageError(f"Suspicious compression: {name}")
            names["/".join(parts)] = entry

        prefix = _archive_root(names)
        if subdirectory:
            prefix = prefix + "/".join(_safe_parts(subdirectory)) + "/"
        files: PackageFiles = {}
        for name, entry in sorted(names.items()):
            if not name.startswith(prefix):
                continue
            if entry.file_size > MAX_FILE_SIZE:
                raise ThemePackageError(f"'{name}' is too large.")
            with archive.open(entry) as source:
                content = source.read(MAX_FILE_SIZE + 1)
            if len(content) != entry.file_size:
                raise ThemePackageError(f"Size mismatch in the archive: {name}")
            _add(files, name[len(prefix) :], content)
    return _with_package_hint(
        files, "The archive" + (f" ({subdirectory})" if subdirectory else "")
    )


def _archive_root(names: Mapping[str, zipfile.ZipInfo]) -> str:
    """``""`` when the files are at the top, else their single top folder + ``/``."""
    tops = {name.split("/")[0] for name in names}
    if MANIFEST_NAME in names or len(tops) != 1:
        return ""
    top = next(iter(tops))
    return f"{top}/" if any(name.startswith(f"{top}/") for name in names) else ""


def package_digest(files: Mapping[str, bytes]) -> str:
    """SHA-256 of paths and contents, sorted (the same rule as plugins)."""
    digest = hashlib.sha256()
    for relative in sorted(files):
        digest.update(relative.encode("utf-8") + b"\x00")
        digest.update(hashlib.sha256(files[relative]).digest())
    return digest.hexdigest()


# --- Checking -----------------------------------------------------------------------------


def bundled_plugins() -> dict[str, str]:
    """The plugins that ship with MCMS: identifier → version."""
    found: dict[str, str] = {}
    for folder in sorted(BUNDLED_ROOT.iterdir()):
        for manifest in sorted(folder.glob("*/plugin.json")):
            try:
                data = json.loads(manifest.read_text("utf-8"))
            except (OSError, ValueError):
                continue
            if isinstance(data, dict) and data.get("identifier") == folder.name:
                found[folder.name] = str(data.get("version", manifest.parent.name))
    return found


def _json(files: PackageFiles, relative: str) -> Any:
    """Parse a JSON file of the package."""
    try:
        return json.loads(files[relative].decode("utf-8"))
    except KeyError as error:
        raise ThemePackageError(
            f"The manifest lists '{relative}', which is missing."
        ) from error
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ThemePackageError(f"'{relative}' is not UTF-8 JSON: {error}") from error


def _text(
    data: Mapping[str, Any], key: str, where: str, *, required: bool = True
) -> str:
    """A string value of the manifest."""
    value = data.get(key, None if required else "")
    if not isinstance(value, str) or (required and not value.strip()):
        raise ThemePackageError(f"{where}: '{key}' must be a non-empty string.")
    return value.strip()


def _file(data: Mapping[str, Any], where: str) -> str:
    """A ``file`` value: a JSON file inside the package."""
    value = _text(data, "file", where)
    parts = value.split("/")
    if value.startswith("/") or any(part in ("", ".", "..") for part in parts):
        raise ThemePackageError(f"{where}: 'file' must be a path inside the package.")
    if not value.endswith(".json"):
        raise ThemePackageError(f"{where}: 'file' must be a .json file.")
    return value


def _list(data: Mapping[str, Any], key: str) -> list[dict[str, Any]]:
    """An optional list of objects of the manifest."""
    value = data.get(key, [])
    if not isinstance(value, list) or not all(isinstance(item, dict) for item in value):
        raise ThemePackageError(f"manifest.json: '{key}' must be a list of objects.")
    return value


def _walk(tree: RenderTree) -> Iterator[RenderNode]:
    """Every node of a tree."""
    yield from tree.nodes.values()


def _texts(tree: RenderTree) -> str:
    """All text values of a tree, joined (to look for a credit)."""
    return " ".join(
        value
        for node in _walk(tree)
        for value in node.values.values()
        if isinstance(value, str)
    )


def _component_registry() -> Any:
    """The installation's components (built-in and from bundled plugins)."""
    from django.apps import apps

    config: Any = apps.get_app_config("mcms_components")
    return config.component_registry


def _check_tree(
    raw: Any,
    where: str,
    credits: Mapping[str, Credit],
    used: set[str],
    plugins: frozenset[str],
    sections: frozenset[str] | None = None,
) -> tuple[dict[str, Any], RenderTree]:
    """
    Check one layout's, page's, section's or template's tree; return its data
    and the tree. ``sections``: the shared sections it may place (``None``:
    none, for sections and templates).
    """
    if not isinstance(raw, dict):
        raise ThemePackageError(f"{where} must hold a render tree (a JSON object).")
    try:
        tree = RenderTreeSerializer().deserialize(raw)
        tree.validate_values(_component_registry())
    except (MCMSError, ValueError, TypeError, KeyError) as error:
        raise ThemePackageError(
            f"{where} is not a valid render tree: {error}"
        ) from error

    unsplash: list[Credit] = []
    for node in _walk(tree):
        label = f"{where}, element {node.id} ({node.component_id})"
        if node.component_id == SHARED_SECTION:
            named = str(node.values.get(SECTION_FIELD) or "").strip()
            if sections is None:
                raise ThemePackageError(
                    f"{label}: a shared section or template cannot place a shared "
                    "section."
                )
            if named not in sections:
                raise ThemePackageError(
                    f"{label}: it places the shared section {named!r}, which is not "
                    "one of the package's sections."
                )
        if node.data_context is not None:
            raise ThemePackageError(
                f"{label}: data contexts read a site's own data; a theme's pages "
                "cannot use them."
            )
        hook = node.values.get("plugin")
        if isinstance(hook, str) and hook.strip():
            owner = hook.strip().split(":")[0]
            if owner not in plugins:
                raise ThemePackageError(
                    f"{label}: the plugin hook {hook!r} needs the plugin {owner!r}; "
                    "list it in the manifest's 'plugins'."
                )
        for key in MEDIA_FIELDS & set(node.values):
            value = node.values[key]
            if not isinstance(value, str) or not value.strip():
                continue
            for address in _addresses(key, value):
                if DATA_IMAGE.match(address):
                    continue
                if UNSPLASH_IMAGE.match(address):
                    credit = credits.get(_without_query(address))
                    if credit is None:
                        raise ThemePackageError(
                            f"{label}: the Unsplash image {_without_query(address)} has "
                            "no credit in the manifest."
                        )
                    used.add(credit.image)
                    unsplash.append(credit)
                    continue
                raise ThemePackageError(
                    f"{label}: pictures in a theme must be data: images or Unsplash "
                    f"images with credits, not {address[:80]!r}."
                )

    if unsplash:
        text = _texts(tree)
        for credit in unsplash:
            if credit.photographer not in text or "Unsplash" not in text:
                raise ThemePackageError(
                    f"{where} shows a photo by {credit.photographer}: it must also show "
                    f'the credit ("{credit.attribution()}").'
                )
    return raw, tree


def _addresses(key: str, value: str) -> list[str]:
    """The addresses in ``src`` or ``poster`` (one) or ``srcset`` (several)."""
    if key != "srcset":
        return [value.strip()]
    return [part.strip().split()[0] for part in value.split(",") if part.strip()]


def _without_query(address: str) -> str:
    """An address without its ``?…`` (Unsplash adds sizes there)."""
    return address.split("?", 1)[0]


def _credits(data: Mapping[str, Any]) -> dict[str, Credit]:
    """The manifest's credits, by image address (without ``?…``)."""
    found: dict[str, Credit] = {}
    for position, item in enumerate(_list(data, "credits"), 1):
        where = f"manifest.json: credit {position}"
        unknown = set(item) - {"image", "photographer", "photographer_url", "photo_url"}
        if unknown:
            raise ThemePackageError(f"{where}: unknown key(s) {sorted(unknown)}.")
        credit = Credit(
            image=_without_query(_text(item, "image", where)),
            photographer=_text(item, "photographer", where),
            photographer_url=_text(item, "photographer_url", where),
            photo_url=_text(item, "photo_url", where),
        )
        if not UNSPLASH_IMAGE.match(credit.image):
            raise ThemePackageError(
                f"{where}: 'image' must be an images.unsplash.com address."
            )
        if not UNSPLASH_PROFILE.match(credit.photographer_url):
            raise ThemePackageError(
                f"{where}: 'photographer_url' must be the photographer's Unsplash "
                "profile (https://unsplash.com/@name)."
            )
        if not UNSPLASH_PHOTO.match(credit.photo_url):
            raise ThemePackageError(
                f"{where}: 'photo_url' must be the photo's Unsplash page "
                "(https://unsplash.com/photos/…)."
            )
        found[credit.image] = credit
    return found


def _plugins(data: Mapping[str, Any]) -> tuple[PackagePlugin, ...]:
    """The manifest's plugins (bundled with MCMS, or from the plugin store)."""
    bundled = bundled_plugins()
    found: list[PackagePlugin] = []
    for position, item in enumerate(_list(data, "plugins"), 1):
        where = f"manifest.json: plugin {position}"
        unknown = set(item) - {"identifier", "requires"}
        if unknown:
            raise ThemePackageError(f"{where}: unknown key(s) {sorted(unknown)}.")
        identifier = _text(item, "identifier", where)
        if not PLUGIN_IDENTIFIER.match(identifier):
            raise ThemePackageError(
                f"{where}: 'identifier' {identifier!r} is not valid."
            )
        if any(plugin.identifier == identifier for plugin in found):
            raise ThemePackageError(f"{where}: {identifier!r} is listed twice.")
        requires = _text(item, "requires", where, required=False)
        if not is_valid_requirement(requires):
            raise ThemePackageError(
                f"{where}: 'requires' must be comparisons such as '>=1.0.0'."
            )
        if identifier in bundled and not satisfies(
            requires, version_key(bundled[identifier])
        ):
            raise ThemePackageError(
                f"{where}: {identifier} ships with MCMS as version {bundled[identifier]}, "
                f"which does not meet {requires!r}."
            )
        found.append(PackagePlugin(identifier, requires, identifier in bundled))
    if len(found) > MAX_PLUGINS:
        raise ThemePackageError(f"A theme needs at most {MAX_PLUGINS} plugins.")
    return tuple(found)


def check_package(files: PackageFiles) -> ThemePackage:
    """
    Check every file of a theme package.

    Raises
    ------
    ThemePackageError
        If the manifest, theme, a layout or page, or a credit is invalid, or
        the package holds an undeclared file; the message says what is wrong.
    """
    manifest = _json(files, MANIFEST_NAME)
    if not isinstance(manifest, dict):
        raise ThemePackageError("manifest.json must be a JSON object.")
    if manifest.get(FORMAT_KEY) != PACKAGE_FORMAT:
        raise ThemePackageError(
            f"manifest.json: '{FORMAT_KEY}' must be {PACKAGE_FORMAT} (this version of "
            "MCMS reads that format)."
        )
    unknown = set(manifest) - MANIFEST_KEYS
    if unknown:
        raise ThemePackageError(f"manifest.json: unknown key(s) {sorted(unknown)}.")

    where = "manifest.json"
    identifier = _text(manifest, "identifier", where)
    if not IDENTIFIER.fullmatch(identifier) or len(identifier) > 50:
        raise ThemePackageError(
            f"{where}: 'identifier' must be lowercase letters, digits and '-' "
            "(at most 50)."
        )
    version = _text(manifest, "version", where)
    if not is_valid_version(version):
        raise ThemePackageError(f"{where}: 'version' must be MAJOR.MINOR.PATCH.")
    requires_mcms = _text(manifest, "requires_mcms", where, required=False)
    if not is_valid_requirement(requires_mcms):
        raise ThemePackageError(
            f"{where}: 'requires_mcms' must be comparisons such as '>=0.4.0'."
        )
    homepage = _text(manifest, "homepage", where, required=False)
    if homepage and not homepage.startswith("https://"):
        raise ThemePackageError(f"{where}: 'homepage' must be an https address.")

    # The theme.
    theme_file = _file({"file": manifest.get("theme")}, f"{where}: theme")
    try:
        theme = read_theme_file(files[theme_file])
    except KeyError as error:
        raise ThemePackageError(
            f"The manifest lists '{theme_file}', which is missing."
        ) from error
    except ThemeImportError as error:
        raise ThemePackageError(f"'{theme_file}': {error}") from error
    theme = {key: value for key, value in theme.items() if key != THEME_FORMAT_KEY}
    found = errors(check_theme(theme))
    if found:
        listed = "; ".join(str(problem) for problem in found[:5])
        raise ThemePackageError(f"'{theme_file}' has {len(found)} error(s): {listed}")
    if file_identifier(theme) != identifier:
        raise ThemePackageError(
            f"'{theme_file}': the theme's identifier ({file_identifier(theme)!r}) must "
            f"be the package's ({identifier!r})."
        )

    credits = _credits(manifest)
    used: set[str] = set()
    package_plugins = _plugins(manifest)
    plugins = frozenset(bundled_plugins()) | {
        item.identifier for item in package_plugins
    }
    declared = {MANIFEST_NAME, theme_file}

    # The shared sections (pages and layouts may place them).
    sections: list[PackageSection] = []
    for position, item in enumerate(_list(manifest, "sections"), 1):
        label = f"{where}: section {position}"
        section_id = _text(item, "identifier", label)
        if not SECTION_IDENTIFIER.match(section_id) or len(section_id) > 100:
            raise ThemePackageError(
                f"{label}: 'identifier' {section_id!r} must be lowercase letters and "
                "digits, with dashes between words."
            )
        if any(section.identifier == section_id for section in sections):
            raise ThemePackageError(f"{label}: two sections are called {section_id!r}.")
        relative = _file(item, label)
        declared.add(relative)
        raw, _tree = _check_tree(
            _json(files, relative), relative, credits, used, plugins
        )
        sections.append(PackageSection(section_id, _text(item, "name", label), raw))
    if len(sections) > MAX_SECTIONS:
        raise ThemePackageError(f"A theme has at most {MAX_SECTIONS} shared sections.")
    section_ids = frozenset(section.identifier for section in sections)

    # The templates (offered in the editor).
    templates: list[PackageTemplate] = []
    for position, item in enumerate(_list(manifest, "templates"), 1):
        label = f"{where}: template {position}"
        unknown = set(item) - {"identifier", "name", "kind", "description", "file"}
        if unknown:
            raise ThemePackageError(f"{label}: unknown key(s) {sorted(unknown)}.")
        template_id = _text(item, "identifier", label)
        if not LAYOUT_IDENTIFIER.match(template_id):
            raise ThemePackageError(
                f"{label}: 'identifier' {template_id!r} is not valid."
            )
        if any(template.identifier == template_id for template in templates):
            raise ThemePackageError(
                f"{label}: two templates are called {template_id!r}."
            )
        kind = _text(item, "kind", label, required=False) or "section"
        if kind not in TEMPLATE_KINDS:
            raise ThemePackageError(
                f"{label}: 'kind' must be one of {', '.join(sorted(TEMPLATE_KINDS))}."
            )
        relative = _file(item, label)
        declared.add(relative)
        raw, _tree = _check_tree(
            _json(files, relative), relative, credits, used, plugins
        )
        templates.append(
            PackageTemplate(
                identifier=template_id,
                name=_text(item, "name", label),
                kind=kind,
                tree=raw,
                description=_text(item, "description", label, required=False),
            )
        )
    if len(templates) > MAX_TEMPLATES:
        raise ThemePackageError(f"A theme has at most {MAX_TEMPLATES} templates.")

    # The layouts.
    layouts: list[PackageLayout] = []
    for position, item in enumerate(_list(manifest, "layouts"), 1):
        label = f"{where}: layout {position}"
        layout_id = _text(item, "identifier", label)
        if not LAYOUT_IDENTIFIER.match(layout_id):
            raise ThemePackageError(
                f"{label}: 'identifier' {layout_id!r} is not valid."
            )
        if any(layout.identifier == layout_id for layout in layouts):
            raise ThemePackageError(f"{label}: two layouts are called {layout_id!r}.")
        relative = _file(item, label)
        declared.add(relative)
        raw, tree = _check_tree(
            _json(files, relative), relative, credits, used, plugins, section_ids
        )
        if MCMSLayout.get_content_node(tree) is None:
            raise ThemePackageError(
                f"'{relative}' has no element marked for the page's content."
            )
        layouts.append(PackageLayout(layout_id, _text(item, "name", label), raw))
    if len(layouts) > MAX_LAYOUTS:
        raise ThemePackageError(f"A theme has at most {MAX_LAYOUTS} layouts.")

    # The pages.
    pages: list[PackagePage] = []
    for position, item in enumerate(_list(manifest, "pages"), 1):
        label = f"{where}: page {position}"
        page_id = _text(item, "identifier", label)
        if not LAYOUT_IDENTIFIER.match(page_id):
            raise ThemePackageError(f"{label}: 'identifier' {page_id!r} is not valid.")
        slug = _text(item, "slug", label)
        if not PAGE_SLUG.match(slug):
            raise ThemePackageError(f"{label}: 'slug' {slug!r} is not valid.")
        path = _text(item, "path", label)
        if not PAGE_PATH.match(path):
            raise ThemePackageError(
                f"{label}: 'path' {path!r} must be '/' or like '/about/' (no parameters)."
            )
        for other in pages:
            if other.identifier == page_id or other.path == path:
                raise ThemePackageError(
                    f"{label}: its identifier or path is used twice."
                )
        layout = item.get("layout")
        if layout is not None and not any(
            entry.identifier == layout for entry in layouts
        ):
            raise ThemePackageError(
                f"{label}: layout {layout!r} is not one of the package's layouts."
            )
        relative = _file(item, label)
        declared.add(relative)
        raw, _tree = _check_tree(
            _json(files, relative), relative, credits, used, plugins, section_ids
        )
        pages.append(
            PackagePage(
                identifier=page_id,
                title=_text(item, "title", label),
                slug=slug,
                path=path,
                tree=raw,
                layout=layout,
                publish=bool(item.get("publish", True)),
            )
        )
    if not pages:
        raise ThemePackageError(
            "A theme package needs at least one page: its sample, which the store "
            "previews."
        )
    if len(pages) > MAX_PAGES:
        raise ThemePackageError(f"A theme has at most {MAX_PAGES} pages.")

    unused = sorted(set(credits) - used)
    if unused:
        raise ThemePackageError(
            f"manifest.json: the credit for {unused[0]} is for an image no page uses."
        )
    for relative in files:
        if relative not in declared and relative not in EXTRA_FILES:
            raise ThemePackageError(
                f"'{relative}' is not listed in manifest.json. A theme package may only "
                "hold the manifest, the files it lists, and README, LICENSE or "
                "CHANGELOG files."
            )

    return ThemePackage(
        identifier=identifier,
        name=_text(manifest, "name", where),
        version=version,
        description=_text(manifest, "description", where, required=False),
        author=_text(manifest, "author", where),
        theme=theme,
        layouts=tuple(layouts),
        pages=tuple(pages),
        sections=tuple(sections),
        templates=tuple(templates),
        plugins=package_plugins,
        credits=tuple(credits.values()),
        requires_mcms=requires_mcms,
        homepage=homepage,
        digest=package_digest(files),
        files=len(files),
        size=sum(len(content) for content in files.values()),
    )
