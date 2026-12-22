"""
The 7th Pixel Studio theme store.

The store is the GitHub repository ``7th-Pixel-Studio/mcms-theme-store``.
Its ``index.json`` lists reviewed themes, in the plugin store's format with
``themes`` in place of ``plugins``::

    {
      "format": 1,
      "themes": [
        {
          "identifier": "business",
          "name": "Business",
          "description": "Clear and trustworthy.",
          "author": "7th Pixel Studio",
          "homepage": "https://github.com/7th-Pixel-Studio/mcms-theme-business",
          "releases": [
            {
              "version": "1.0.0",
              "repository": "7th-Pixel-Studio/mcms-theme-business",
              "commit": "<40-character SHA>",
              "path": "",
              "sha256": "<digest of the package's files>",
              "requires_mcms": ">=0.4.0"
            }
          ]
        }
      ]
    }

MCMS reads it over HTTPS (``MCMS_THEME_STORE_URL``), downloads a release's
pinned commit from ``codeload.github.com``, and installs it only if its
identifier, version and digest match. The store publishes previews of each
release under ``MCMS_THEME_STORE_PREVIEWS_URL``: ``<theme>/<version>/``
(``index.html`` is the first page, and ``<page>.html`` each page), with
``desktop.png`` and ``phone.png`` screenshots.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Final

from mcms.design.checker import IDENTIFIER
from mcms.plugins.exceptions import PluginStoreError
from mcms.plugins.manifest import is_valid_version
from mcms.plugins.requirements import is_valid_requirement, satisfies
from mcms.plugins.store import (
    ARCHIVE_URL,
    COMMIT_PATTERN,
    DIGEST_PATTERN,
    INDEX_FORMAT,
    MAX_INDEX_SIZE,
    REPOSITORY_PATTERN,
    Fetcher,
    fetch_url,
    version_key,
)
from mcms.themestore import settings as store_settings
from mcms.themestore.exceptions import ThemeStoreError
from mcms.themestore.package import PLUGIN_IDENTIFIER

#: Largest repository archive accepted (20 MiB; a theme is far smaller).
MAX_ARCHIVE_SIZE: Final[int] = 20 * 1024 * 1024

__all__ = [
    "INDEX_FORMAT",
    "StoreIndex",
    "StoreRelease",
    "StoreTheme",
    "ThemeStoreClient",
    "parse_index",
    "version_key",
]


@dataclass(frozen=True, slots=True)
class StoreRelease:
    """One reviewed version of a store theme."""

    version: str
    repository: str
    commit: str
    sha256: str
    path: str = ""
    requires_mcms: str = ""
    #: Identifiers of the plugins the release needs (as its manifest lists
    #: them), shown before installing; the package itself is what counts.
    plugins: tuple[str, ...] = ()

    @property
    def compatible(self) -> bool:
        """Whether the running MCMS meets the release's ``requires_mcms``."""
        return satisfies(self.requires_mcms)

    @property
    def archive_url(self) -> str:
        """The URL of the pinned commit's ZIP archive."""
        return ARCHIVE_URL.format(repository=self.repository, commit=self.commit)

    @property
    def source_url(self) -> str:
        """The pinned commit on GitHub (for people to read)."""
        folder = (
            f"/tree/{self.commit}/{self.path}" if self.path else f"/tree/{self.commit}"
        )
        return f"https://github.com/{self.repository}{folder}"


@dataclass(frozen=True, slots=True)
class StoreTheme:
    """A theme listed in the store."""

    identifier: str
    name: str
    description: str
    author: str
    releases: tuple[StoreRelease, ...]
    homepage: str = ""

    @property
    def latest(self) -> StoreRelease:
        """The newest release the running MCMS meets (or the newest of all)."""
        compatible = [release for release in self.releases if release.compatible]
        return max(
            compatible or self.releases, key=lambda item: version_key(item.version)
        )

    def release(self, version: str) -> StoreRelease | None:
        """The release of ``version``, if listed."""
        return next((item for item in self.releases if item.version == version), None)

    def preview_url(self, version: str | None = None) -> str | None:
        """The store's preview of a release (default: the latest)."""
        base = store_settings.previews_url()
        if base is None:
            return None
        return f"{base}/{self.identifier}/{version or self.latest.version}/"

    def screenshot_url(
        self, device: str = "desktop", version: str | None = None
    ) -> str | None:
        """A screenshot of the preview: ``desktop`` or ``phone``."""
        preview = self.preview_url(version)
        return f"{preview}{device}.png" if preview else None


@dataclass(frozen=True, slots=True)
class StoreIndex:
    """The store's list of themes."""

    themes: tuple[StoreTheme, ...] = field(default_factory=tuple)

    def get(self, identifier: str) -> StoreTheme | None:
        """A listed theme, if any."""
        return next(
            (item for item in self.themes if item.identifier == identifier), None
        )


# --- Parsing ------------------------------------------------------------------------------


def _text(data: dict[str, Any], key: str, where: str, *, required: bool = True) -> str:
    value = data.get(key, None if required else "")
    if not isinstance(value, str) or (required and not value.strip()):
        raise ThemeStoreError(f"{where}.{key} must be a non-empty string.")
    return value


def parse_index(data: Any) -> StoreIndex:
    """
    Validate a parsed ``index.json``.

    Raises
    ------
    ThemeStoreError
        If the index is not in the expected format; the message names the
        entry.
    """
    if not isinstance(data, dict):
        raise ThemeStoreError("The store index must be a JSON object.")
    if data.get("format") != INDEX_FORMAT:
        raise ThemeStoreError(
            f"The store index uses format {data.get('format')!r}; this version of "
            f"MCMS reads format {INDEX_FORMAT}."
        )
    entries = data.get("themes")
    if not isinstance(entries, list):
        raise ThemeStoreError("The store index must have a 'themes' list.")
    themes: list[StoreTheme] = []
    seen: set[str] = set()
    for position, entry in enumerate(entries):
        where = f"themes[{position}]"
        if not isinstance(entry, dict):
            raise ThemeStoreError(f"{where} must be an object.")
        identifier = _text(entry, "identifier", where)
        if not IDENTIFIER.fullmatch(identifier) or identifier in seen:
            raise ThemeStoreError(
                f"{where}.identifier {identifier!r} is invalid or repeated."
            )
        seen.add(identifier)
        releases = entry.get("releases")
        if not isinstance(releases, list) or not releases:
            raise ThemeStoreError(f"{where}.releases must be a non-empty list.")
        parsed = tuple(
            _release(item, f"{where}.releases[{index}]")
            for index, item in enumerate(releases)
        )
        if len({item.version for item in parsed}) != len(parsed):
            raise ThemeStoreError(f"{where} lists a version twice.")
        homepage = _text(entry, "homepage", where, required=False)
        if homepage and not homepage.startswith("https://"):
            raise ThemeStoreError(f"{where}.homepage must be an https URL.")
        themes.append(
            StoreTheme(
                identifier=identifier,
                name=_text(entry, "name", where),
                description=_text(entry, "description", where, required=False),
                author=_text(entry, "author", where),
                releases=parsed,
                homepage=homepage,
            )
        )
    return StoreIndex(themes=tuple(themes))


def _release(entry: Any, where: str) -> StoreRelease:
    if not isinstance(entry, dict):
        raise ThemeStoreError(f"{where} must be an object.")
    version = _text(entry, "version", where)
    if not is_valid_version(version):
        raise ThemeStoreError(f"{where}.version must be MAJOR.MINOR.PATCH.")
    repository = _text(entry, "repository", where)
    if not REPOSITORY_PATTERN.match(repository):
        raise ThemeStoreError(f"{where}.repository must be 'owner/name'.")
    commit = _text(entry, "commit", where)
    if not COMMIT_PATTERN.match(commit):
        raise ThemeStoreError(f"{where}.commit must be a 40-character commit SHA.")
    digest = _text(entry, "sha256", where)
    if not DIGEST_PATTERN.match(digest):
        raise ThemeStoreError(f"{where}.sha256 must be 64 hexadecimal characters.")
    path = _text(entry, "path", where, required=False).strip("/")
    if path and any(part in ("", ".", "..") for part in path.split("/")):
        raise ThemeStoreError(f"{where}.path must be a folder inside the repository.")
    requires_mcms = _text(entry, "requires_mcms", where, required=False).strip()
    if not is_valid_requirement(requires_mcms):
        raise ThemeStoreError(
            f"{where}.requires_mcms must be comparisons such as '>=0.4.0'."
        )
    plugins = entry.get("plugins", [])
    if not isinstance(plugins, list) or not all(
        isinstance(item, str) and PLUGIN_IDENTIFIER.match(item) for item in plugins
    ):
        raise ThemeStoreError(f"{where}.plugins must be a list of plugin identifiers.")
    return StoreRelease(
        version=version,
        repository=repository,
        commit=commit,
        sha256=digest,
        path=path,
        requires_mcms=requires_mcms,
        plugins=tuple(plugins),
    )


# --- Fetching -----------------------------------------------------------------------------


class ThemeStoreClient:
    """Read the theme store's index and download releases."""

    def __init__(
        self, url: str, *, timeout: float = 10.0, fetcher: Fetcher | None = None
    ) -> None:
        """Create a client for the index at ``url``."""
        self.url = url
        self.timeout = timeout
        self.fetcher: Fetcher = fetcher or fetch_url

    def _fetch(self, url: str, timeout: float, limit: int) -> bytes:
        try:
            return self.fetcher(url, timeout, limit)
        except PluginStoreError as error:
            raise ThemeStoreError(str(error)) from error

    def index(self) -> StoreIndex:
        """
        Download and validate the index.

        Raises
        ------
        ThemeStoreError
            If the store cannot be reached or its index is invalid.
        """
        body = self._fetch(self.url, self.timeout, MAX_INDEX_SIZE)
        try:
            data = json.loads(body.decode("utf-8"))
        except (UnicodeError, json.JSONDecodeError) as error:
            raise ThemeStoreError(
                f"The store index is not valid JSON: {error}"
            ) from error
        return parse_index(data)

    def download(self, release: StoreRelease) -> bytes:
        """Download a release's pinned commit as a ZIP archive."""
        return self._fetch(release.archive_url, self.timeout * 6, MAX_ARCHIVE_SIZE)
