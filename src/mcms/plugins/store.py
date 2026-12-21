"""
The 7th Pixel Studio plugin store.

The store is the GitHub repository ``7th-Pixel-Studio/mcms-plugin-store``. Its
``index.json`` lists the reviewed plugins; a release is added only when an
organisation member approves it. Each release pins:

* ``repository`` and ``commit``: the plugin's GitHub repository and the exact
  commit that was reviewed (a 40-character SHA, never a branch or tag);
* ``path``: the plugin's folder in that repository (``""`` for the top);
* ``sha256``: the digest of the plugin's files (see
  :func:`mcms.plugins.package.check_package`), so what is installed is exactly
  what was reviewed;
* ``requires_mcms`` (optional, 0.3.0): the MCMS versions the release works
  with. The latest release is the newest one the running MCMS meets.

MCMS reads the index over HTTPS (``MCMS_PLUGIN_STORE_URL``), downloads the
pinned commit from ``codeload.github.com``, and installs the plugin only if
its identifier, version and digest match the index. Requests have a timeout
and a size limit, follow no redirects, and use HTTPS only.
"""

from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import PurePosixPath
from typing import Any, Final
from urllib.parse import urlsplit

from mcms.plugins.exceptions import PluginStoreError
from mcms.plugins.manifest import is_valid_identifier, is_valid_version
from mcms.plugins.requirements import is_valid_requirement, satisfies

#: Format version of ``index.json`` this MCMS reads.
INDEX_FORMAT: Final[int] = 1

#: Largest index accepted (2 MiB).
MAX_INDEX_SIZE: Final[int] = 2 * 1024 * 1024

#: Largest repository archive accepted (50 MiB).
MAX_ARCHIVE_SIZE: Final[int] = 50 * 1024 * 1024

#: Where pinned commits are downloaded from.
ARCHIVE_URL: Final[str] = "https://codeload.github.com/{repository}/zip/{commit}"

REPOSITORY_PATTERN: Final[re.Pattern[str]] = re.compile(
    r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})/[A-Za-z0-9._-]{1,100}$"
)
COMMIT_PATTERN: Final[re.Pattern[str]] = re.compile(r"^[0-9a-f]{40}$")
DIGEST_PATTERN: Final[re.Pattern[str]] = re.compile(r"^[0-9a-f]{64}$")

#: Fetches ``url`` and returns its body; raises PluginStoreError on failure.
Fetcher = Callable[[str, float, int], bytes]


@dataclass(frozen=True, slots=True)
class StoreRelease:
    """One reviewed version of a store plugin."""

    version: str
    repository: str
    commit: str
    sha256: str
    path: str = ""
    #: The MCMS versions it works with (``">=0.3.0"``; empty: any).
    requires_mcms: str = ""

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
class StorePlugin:
    """A plugin listed in the store."""

    identifier: str
    name: str
    description: str
    author: str
    releases: tuple[StoreRelease, ...]
    homepage: str = ""

    @property
    def latest(self) -> StoreRelease:
        """
        The highest version that works with the running MCMS, or the highest
        version when none does (installing it is then refused, saying why).
        """
        compatible = [release for release in self.releases if release.compatible]
        return max(
            compatible or self.releases,
            key=lambda release: version_key(release.version),
        )

    def release(self, version: str) -> StoreRelease | None:
        """Return the release of ``version``, if listed."""
        for release in self.releases:
            if release.version == version:
                return release
        return None


@dataclass(frozen=True, slots=True)
class StoreIndex:
    """The store's list of plugins."""

    plugins: tuple[StorePlugin, ...] = field(default_factory=tuple)

    def get(self, identifier: str) -> StorePlugin | None:
        """Return a listed plugin, if any."""
        for plugin in self.plugins:
            if plugin.identifier == identifier:
                return plugin
        return None


def version_key(version: str) -> tuple[int, int, int]:
    """Return a version (``MAJOR.MINOR.PATCH``) as a sortable tuple."""
    major, minor, patch = (int(part) for part in version.split("."))
    return major, minor, patch


# --- Reading the index ---------------------------------------------------------------


def parse_index(data: Any) -> StoreIndex:
    """
    Validate a decoded ``index.json`` and return it.

    Raises
    ------
    PluginStoreError
        If anything in it is not as expected (the message says where).
    """
    if not isinstance(data, dict):
        raise PluginStoreError("The store index must be a JSON object.")
    if data.get("format") != INDEX_FORMAT:
        raise PluginStoreError(
            f"The store index has format {data.get('format')!r}; this MCMS reads "
            f"format {INDEX_FORMAT}. Update MCMS to use the store."
        )
    entries = data.get("plugins")
    if not isinstance(entries, list):
        raise PluginStoreError("The store index must have a 'plugins' list.")

    plugins: list[StorePlugin] = []
    seen: set[str] = set()
    for position, entry in enumerate(entries):
        plugin = _parse_plugin(entry, f"plugins[{position}]")
        if plugin.identifier in seen:
            raise PluginStoreError(f"The store lists '{plugin.identifier}' twice.")
        seen.add(plugin.identifier)
        plugins.append(plugin)
    return StoreIndex(plugins=tuple(sorted(plugins, key=lambda p: p.name.lower())))


def _text(entry: dict[str, Any], key: str, where: str, *, required: bool = True) -> str:
    """Return a string value of the index."""
    value = entry.get(key, None if required else "")
    if not isinstance(value, str) or (required and not value.strip()):
        raise PluginStoreError(f"{where}.{key} must be a non-empty string.")
    if len(value) > 2000:
        raise PluginStoreError(f"{where}.{key} is too long.")
    return value


def _parse_plugin(entry: Any, where: str) -> StorePlugin:
    """Validate one plugin of the index."""
    if not isinstance(entry, dict):
        raise PluginStoreError(f"{where} must be an object.")
    identifier = _text(entry, "identifier", where)
    if not is_valid_identifier(identifier):
        raise PluginStoreError(f"{where}.identifier is not a valid plugin identifier.")
    homepage = _text(entry, "homepage", where, required=False)
    if homepage and urlsplit(homepage).scheme != "https":
        raise PluginStoreError(f"{where}.homepage must be an https URL.")
    releases = entry.get("releases")
    if not isinstance(releases, list) or not releases:
        raise PluginStoreError(f"{where}.releases must be a non-empty list.")
    parsed = tuple(
        _parse_release(release, f"{where}.releases[{index}]")
        for index, release in enumerate(releases)
    )
    versions = [release.version for release in parsed]
    if len(set(versions)) != len(versions):
        raise PluginStoreError(f"{where} lists a version twice.")
    return StorePlugin(
        identifier=identifier,
        name=_text(entry, "name", where),
        description=_text(entry, "description", where),
        author=_text(entry, "author", where),
        homepage=homepage,
        releases=parsed,
    )


def _parse_release(entry: Any, where: str) -> StoreRelease:
    """Validate one release of the index."""
    if not isinstance(entry, dict):
        raise PluginStoreError(f"{where} must be an object.")
    version = _text(entry, "version", where)
    if not is_valid_version(version):
        raise PluginStoreError(f"{where}.version must be MAJOR.MINOR.PATCH.")
    repository = _text(entry, "repository", where)
    if not REPOSITORY_PATTERN.fullmatch(repository) or ".." in repository:
        raise PluginStoreError(f"{where}.repository must be 'owner/name'.")
    commit = _text(entry, "commit", where)
    if not COMMIT_PATTERN.fullmatch(commit):
        raise PluginStoreError(
            f"{where}.commit must be a full 40-character commit SHA."
        )
    digest = _text(entry, "sha256", where)
    if not DIGEST_PATTERN.fullmatch(digest):
        raise PluginStoreError(f"{where}.sha256 must be 64 lower-case hex digits.")
    path = _text(entry, "path", where, required=False).strip("/")
    if path and (
        "\\" in path
        or "\x00" in path
        or PurePosixPath(path).is_absolute()
        or any(part in ("", ".", "..") for part in path.split("/"))
    ):
        raise PluginStoreError(f"{where}.path must be a folder inside the repository.")
    requires_mcms = _text(entry, "requires_mcms", where, required=False).strip()
    if not is_valid_requirement(requires_mcms):
        raise PluginStoreError(
            f"{where}.requires_mcms must be comparisons such as '>=0.3.0'."
        )
    return StoreRelease(
        version=version,
        repository=repository,
        commit=commit,
        sha256=digest,
        path=path,
        requires_mcms=requires_mcms,
    )


# --- Fetching ----------------------------------------------------------------------------


class _NoRedirects(urllib.request.HTTPRedirectHandler):
    """Refuse redirects: the store's URLs are fixed."""

    def redirect_request(self, *args: Any, **kwargs: Any) -> None:
        """Never follow a redirect."""
        return None


def fetch_url(url: str, timeout: float, max_bytes: int) -> bytes:
    """
    Return the body of an HTTPS ``url`` (no redirects, at most ``max_bytes``).

    Raises
    ------
    PluginStoreError
        If the URL is not HTTPS, the request fails or times out, the status
        is not 200, or the body is too large.
    """
    if urlsplit(url).scheme != "https":
        raise PluginStoreError(f"Only https URLs are used: {url}")
    opener = urllib.request.build_opener(_NoRedirects)
    request = urllib.request.Request(
        url, headers={"User-Agent": "django-mcms plugin store", "Accept": "*/*"}
    )
    try:
        with opener.open(request, timeout=timeout) as response:
            if response.status != 200:
                raise PluginStoreError(f"{url} answered {response.status}.")
            body: bytes = response.read(max_bytes + 1)
    except PluginStoreError:
        raise
    except urllib.error.HTTPError as error:
        raise PluginStoreError(f"{url} answered {error.code}.") from error
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        raise PluginStoreError(f"Could not reach {url}: {error}") from error
    if len(body) > max_bytes:
        raise PluginStoreError(
            f"{url} is larger than {max_bytes // (1024 * 1024)} MiB."
        )
    return body


class StoreClient:
    """Read the store index and download releases."""

    def __init__(
        self,
        url: str,
        *,
        timeout: float = 10.0,
        fetcher: Fetcher | None = None,
    ) -> None:
        """Create a client for the index at ``url``."""
        self.url = url
        self.timeout = timeout
        self.fetcher: Fetcher = fetcher or fetch_url

    def index(self) -> StoreIndex:
        """
        Download and validate the index.

        Raises
        ------
        PluginStoreError
            If the store cannot be reached or its index is invalid.
        """
        body = self.fetcher(self.url, self.timeout, MAX_INDEX_SIZE)
        try:
            data = json.loads(body.decode("utf-8"))
        except (UnicodeError, json.JSONDecodeError) as error:
            raise PluginStoreError(
                f"The store index is not valid JSON: {error}"
            ) from error
        return parse_index(data)

    def download(self, release: StoreRelease) -> bytes:
        """Download a release's pinned commit as a ZIP archive."""
        return self.fetcher(release.archive_url, self.timeout * 6, MAX_ARCHIVE_SIZE)
