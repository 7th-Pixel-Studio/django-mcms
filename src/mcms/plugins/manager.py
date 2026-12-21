"""
Managing plugins: which are on, installing and removing them, and their assets.

There are two kinds of plugins:

* **Bundled** plugins ship with MCMS (``mcms/plugins/bundled``). They are
  always on and cannot be replaced.
* **Installed** plugins live in ``MCMS_PLUGINS_ROOT`` and have a database
  record. They start off; a superuser turns them on. Uploaded ZIPs are not
  reviewed: their editor scripts and styles load only if a superuser allows
  it. Store plugins are reviewed.

Installing another version of an installed plugin updates it; the newest
``MAX_KEPT_VERSIONS`` versions keep their files, so a plugin can be rolled
back.

Assets are served from where the plugin's files are, by
:func:`mcms.plugins.views.plugin_asset`; nothing is copied into the code's
static folders.
"""

from __future__ import annotations

import logging
import tempfile
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import IO, Any, Final

from django.urls import NoReverseMatch, reverse
from django.utils.html import format_html_join

from mcms.core.exceptions import MCMSError
from mcms.plugins import settings as plugin_settings
from mcms.plugins.exceptions import (
    PluginAlreadyInstalledError,
    PluginDependencyError,
    PluginError,
    PluginInstallationError,
    PluginNotFoundError,
    PluginsNotConfiguredError,
    PluginStoreError,
)
from mcms.plugins.installer import InstalledPackage, PluginInstaller
from mcms.plugins.manifest import PluginManifestLoader
from mcms.plugins.package import PackageSummary, check_package
from mcms.plugins.plugin import (
    EDITOR_RESOURCES,
    RESOURCE_DIRECTORIES,
    SITE_RESOURCES,
    MCMSPlugin,
    PluginSource,
)
from mcms.plugins.registry import PluginRegistry
from mcms.plugins.repository import PluginRecord, PluginRepository, VersionRecord
from mcms.plugins.requirements import normalise, running_version
from mcms.plugins.setting_fields import resolve_values
from mcms.plugins.store import StoreClient, StoreIndex, StoreRelease, version_key
from mcms.templates.definition import TemplateDefinition

logger = logging.getLogger(__name__)

#: Versions whose files are kept per plugin (the current one included).
MAX_KEPT_VERSIONS: Final[int] = 3

#: Cache key of the store index.
STORE_CACHE_KEY: Final[str] = "mcms:plugin-store:index"

#: URL name of the view that serves plugin assets (in ``mcms.urls``).
ASSET_URL_NAME: Final[str] = "mcms-plugin-asset"


@dataclass(frozen=True, slots=True)
class EnabledPlugin:
    """A plugin that is on: its manifest, where its files are, and its rights."""

    plugin: MCMSPlugin
    directory: Path
    source: PluginSource
    #: Whether its editor scripts and styles may load.
    editor_assets: bool
    #: Changes when the files change (cache key of asset URLs).
    checksum: str


class PluginManager:
    """Find, install, turn on and off, and remove plugins."""

    def __init__(
        self,
        bundled: PluginRegistry,
        *,
        bundled_root: Path = plugin_settings.BUNDLED_ROOT,
        repository: PluginRepository | None = None,
    ) -> None:
        """
        Create the manager.

        ``bundled`` holds the plugins that ship with MCMS, found in
        ``bundled_root`` (see :func:`mcms.plugins.builtin.register_builtin_plugins`).
        """
        self.plugin_registry = bundled
        self.bundled_root = Path(bundled_root)
        self.repository = repository or PluginRepository()
        self.manifest_loader = PluginManifestLoader()
        self._bundled_checksums: dict[str, str] = {}
        #: Manifests of installed plugins, by (identifier, version, checksum).
        self._manifests: dict[tuple[str, str, str], MCMSPlugin] = {}
        #: Plugin templates, by (identifier, version, checksum, file).
        self._templates: dict[tuple[str, str, str, str], TemplateDefinition] = {}

    # --- Where plugins are -------------------------------------------------------

    @property
    def configured(self) -> bool:
        """Whether plugins can be installed (``MCMS_PLUGINS_ROOT`` is set)."""
        return plugin_settings.plugins_root() is not None

    def installer(self) -> PluginInstaller:
        """
        Return an installer for ``MCMS_PLUGINS_ROOT``.

        Raises
        ------
        PluginsNotConfiguredError
            If ``MCMS_PLUGINS_ROOT`` is not set.
        """
        root = plugin_settings.plugins_root()
        if root is None:
            raise PluginsNotConfiguredError(
                "Plugins cannot be installed: set MCMS_PLUGINS_ROOT to a folder "
                "outside your code that the web server can write to."
            )
        return PluginInstaller(root, reserved=self.plugin_registry.keys())

    def bundled_directory(self, plugin: MCMSPlugin) -> Path:
        """Return the folder of a bundled plugin."""
        return self.bundled_root / plugin.identifier / plugin.version

    # --- What is on ------------------------------------------------------------------

    def enabled(self) -> list[EnabledPlugin]:
        """
        Return every plugin that is on: bundled ones, then active installed ones.

        Plugins come after the plugins they depend on. An installed plugin
        whose files are missing or no longer valid is left out (and logged),
        so one broken plugin never stops a page.
        """
        plugins = [
            EnabledPlugin(
                plugin=plugin,
                directory=self.bundled_directory(plugin),
                source=PluginSource.BUNDLED,
                editor_assets=True,
                checksum=self._bundled_checksum(plugin),
            )
            for _identifier, plugin in sorted(self.plugin_registry.items())
        ]
        root = plugin_settings.plugins_root()
        if root is not None:
            for record in self.repository.active():
                loaded = self._load_installed(root, record)
                if loaded is not None:
                    plugins.append(loaded)
        return _dependency_order(plugins)

    def _load_installed(self, root: Path, record: PluginRecord) -> EnabledPlugin | None:
        """Return an active installed plugin, or ``None`` if its files are broken."""
        key = (record.identifier, record.version, record.checksum)
        directory = root / record.identifier / record.version
        plugin = self._manifests.get(key)
        if plugin is None:
            try:
                plugin = self.manifest_loader.load(directory)
            except (PluginError, OSError) as error:
                logger.error(
                    "Plugin %s %s is active but cannot be loaded: %s",
                    record.identifier,
                    record.version,
                    error,
                )
                return None
            if plugin.identifier != record.identifier:
                logger.error("Plugin folder %s holds another plugin.", directory)
                return None
            self._manifests[key] = plugin
        return EnabledPlugin(
            plugin=plugin,
            directory=directory,
            source=record.source,
            editor_assets=record.editor_assets_enabled,
            checksum=record.checksum,
        )

    def _bundled_checksum(self, plugin: MCMSPlugin) -> str:
        """Return (and remember) the checksum of a bundled plugin's files."""
        checksum = self._bundled_checksums.get(plugin.identifier)
        if checksum is None:
            checksum = check_package(self.bundled_directory(plugin), plugin).digest
            self._bundled_checksums[plugin.identifier] = checksum
        return checksum

    def enabled_identifiers(self) -> set[str]:
        """Return the identifiers of the plugins that are on."""
        identifiers = set(self.plugin_registry.keys())
        identifiers.update(record.identifier for record in self.repository.active())
        return identifiers

    # --- Templates -----------------------------------------------------------------------

    def templates(self) -> dict[str, TemplateDefinition]:
        """
        Return the MCMS templates of the plugins that are on.

        Keys are ``<plugin identifier>/<template identifier>``, so they never
        clash with the built-in templates or with each other. A template that
        cannot be read is left out (and logged).
        """
        found: dict[str, TemplateDefinition] = {}
        for enabled in self.enabled():
            plugin = enabled.plugin
            for name in plugin.templates:
                key = (plugin.identifier, plugin.version, enabled.checksum, name)
                definition = self._templates.get(key)
                if definition is None:
                    definition = self._load_template(enabled, name)
                    if definition is None:
                        continue
                    self._templates[key] = definition
                found[f"{plugin.identifier}/{definition.identifier}"] = definition
        return found

    @staticmethod
    def _load_template(enabled: EnabledPlugin, name: str) -> TemplateDefinition | None:
        """Read one template file of a plugin; ``None`` (logged) if it is invalid."""
        from mcms.templates.serialization import TemplateSerializer
        from mcms.templates.validator import validate_template

        path = enabled.directory / "templates" / PurePosixPath(name)
        try:
            definition = TemplateSerializer().from_json(path.read_text("utf-8"))
            validate_template(definition)
        except (MCMSError, OSError, ValueError, TypeError, KeyError) as error:
            logger.error(
                "Template %s of plugin %s cannot be read: %s",
                name,
                enabled.plugin.identifier,
                error,
            )
            return None
        return definition

    # --- Assets ------------------------------------------------------------------------

    # --- Settings (M13a) --------------------------------------------------------------

    def plugins_with_settings(self) -> list[MCMSPlugin]:
        """The plugins that are on and declare settings, by identifier."""
        return sorted(
            (enabled.plugin for enabled in self.enabled() if enabled.plugin.settings),
            key=lambda plugin: plugin.identifier,
        )

    def settings_for(self, site_id: int) -> dict[str, dict[str, Any]]:
        """
        Return the setting values of every plugin that is on, for one site.

        ``{plugin identifier: {setting name: value}}``; a site's value when it
        has set a valid one, else the plugin's default. Values are JSON (dates
        and times as ISO text).
        """
        from mcms.plugins.models.settings import PluginSettingsModel

        plugins = self.plugins_with_settings()
        if not plugins:
            return {}
        stored = dict(
            PluginSettingsModel.objects.filter(
                site_id=site_id, plugin__in=[plugin.identifier for plugin in plugins]
            ).values_list("plugin", "values")
        )
        return {
            plugin.identifier: resolve_values(
                plugin.settings, stored.get(plugin.identifier)
            )
            for plugin in plugins
        }

    def asset_urls(self, kind: str) -> list[str]:
        """
        Return the URLs of one kind of asset of every plugin that is on.

        ``kind`` is ``"js"`` or ``"css"`` (public site) or ``"editor_js"`` or
        ``"editor_css"`` (editor; only plugins whose editor assets are enabled).
        """
        if kind not in SITE_RESOURCES + EDITOR_RESOURCES:
            raise ValueError(f"Unknown asset kind: {kind!r}")
        urls: list[str] = []
        for enabled in self.enabled():
            if kind in EDITOR_RESOURCES and not enabled.editor_assets:
                continue
            for name in enabled.plugin.resources(kind):
                url = self._asset_url(enabled, f"{RESOURCE_DIRECTORIES[kind]}/{name}")
                if url:
                    urls.append(url)
        return urls

    def _asset_url(self, enabled: EnabledPlugin, path: str) -> str | None:
        """Return the URL of one asset (``None`` if the asset view is not routed)."""
        try:
            url = reverse(
                ASSET_URL_NAME,
                kwargs={
                    "identifier": enabled.plugin.identifier,
                    "version": enabled.plugin.version,
                    "path": path,
                },
            )
        except NoReverseMatch:
            logger.warning(
                "Plugin assets need the URL %r: include mcms.urls in your URLconf.",
                ASSET_URL_NAME,
            )
            return None
        return f"{url}?v={enabled.checksum[:12]}" if enabled.checksum else url

    def script_tags(self, *, editor: bool = False) -> str:
        """Return ``<script>`` tags for the plugins' scripts (deferred)."""
        urls = self.asset_urls("editor_js" if editor else "js")
        return format_html_join(
            "\n", '<script src="{}" defer></script>', ((u,) for u in urls)
        )

    def style_tags(self, *, editor: bool = False) -> str:
        """Return ``<link>`` tags for the plugins' styles."""
        urls = self.asset_urls("editor_css" if editor else "css")
        return format_html_join(
            "\n", '<link rel="stylesheet" href="{}">', ((u,) for u in urls)
        )

    def find_asset(self, identifier: str, version: str, path: str) -> Path | None:
        """
        Return the file of an asset a plugin that is on may serve, else ``None``.

        Only declared scripts and styles are served (never ``plugin.json``,
        templates or other files), editor ones only when allowed, and never
        through a link or outside the plugin's folder.
        """
        for enabled in self.enabled():
            plugin = enabled.plugin
            if plugin.identifier != identifier or plugin.version != version:
                continue
            kinds = SITE_RESOURCES + (EDITOR_RESOURCES if enabled.editor_assets else ())
            declared = {
                f"{RESOURCE_DIRECTORIES[kind]}/{name}"
                for kind in kinds
                for name in plugin.resources(kind)
            }
            if path not in declared:
                return None
            file = enabled.directory.joinpath(*PurePosixPath(path).parts)
            try:
                resolved = file.resolve(strict=True)
            except OSError:
                return None
            directory = enabled.directory.resolve()
            if (
                not resolved.is_relative_to(directory)
                or resolved != directory.joinpath(*PurePosixPath(path).parts)
                or not resolved.is_file()
            ):
                return None
            return resolved
        return None

    # --- Installing and removing --------------------------------------------------------

    def install(
        self,
        source: Path,
        *,
        origin: PluginSource = PluginSource.UPLOAD,
        reviewed: bool = False,
        installed_by: str = "",
    ) -> PluginRecord:
        """
        Install the package at ``source`` (a ZIP or a folder).

        A new plugin starts off. If the plugin is installed already, this
        is an **update** (or a change of version): the new version becomes the
        current one, the plugin stays on or off, and earlier versions are kept
        for rolling back (see ``MAX_KEPT_VERSIONS``).

        Raises
        ------
        PluginsNotConfiguredError
            If ``MCMS_PLUGINS_ROOT`` is not set.
        PluginAlreadyInstalledError
            If this version is installed already (to go back to a kept
            version, roll back).
        PluginDependencyError
            If the plugin is on and the new version needs a plugin that is not.
        PluginInstallationError
            If the package is refused; nothing changes.
        """
        return self._install(
            source, origin=origin, reviewed=reviewed, installed_by=installed_by
        )

    def _install(
        self,
        source: Path,
        *,
        origin: PluginSource,
        reviewed: bool,
        installed_by: str,
        subdirectory: str = "",
        verify: Callable[[MCMSPlugin, PackageSummary], None] | None = None,
    ) -> PluginRecord:
        """Install files, then record them; on any failure remove the new files."""
        installer = self.installer()
        try:
            package: InstalledPackage = installer.install(
                source, subdirectory=subdirectory, verify=verify
            )
        except PluginAlreadyInstalledError as error:
            raise self._explain_installed(str(error)) from None
        plugin = package.plugin
        try:
            if not self.repository.exists(plugin.identifier):
                return self.repository.create(
                    plugin,
                    source=origin,
                    reviewed=reviewed,
                    checksum=package.summary.digest,
                    installed_by=installed_by,
                )
            current = self.repository.get(plugin.identifier)
            if current.active:
                self._require_dependencies(plugin, current.name)
            record = self.repository.add_version(
                plugin,
                source=origin,
                reviewed=reviewed,
                checksum=package.summary.digest,
                installed_by=installed_by,
            )
        except Exception:
            installer.remove(plugin.identifier, plugin.version)
            raise
        self._prune(plugin.identifier)
        return record

    def _explain_installed(self, message: str) -> PluginAlreadyInstalledError:
        """Add advice to an "already installed" error from the installer."""
        return PluginAlreadyInstalledError(
            f"{message} If it is an earlier version, roll back to it instead."
        )

    def install_upload(
        self, upload: IO[bytes], *, installed_by: str = ""
    ) -> PluginRecord:
        """
        Install an uploaded ZIP (not reviewed; it starts off).

        The upload is copied to a temporary file inside ``MCMS_PLUGINS_ROOT``
        (never into the code's folders), and refused if larger than
        ``MCMS_PLUGINS_MAX_UPLOAD_SIZE``.
        """
        installer = self.installer()
        limit = plugin_settings.max_upload_size()
        staging = installer.root / ".staging"
        staging.mkdir(exist_ok=True)
        with tempfile.NamedTemporaryFile(
            dir=staging, prefix="upload-", suffix=".zip"
        ) as temporary:
            size = 0
            while chunk := upload.read(64 * 1024):
                size += len(chunk)
                if size > limit:
                    raise PluginInstallationError(
                        f"The ZIP is larger than {limit // (1024 * 1024)} MiB "
                        "(MCMS_PLUGINS_MAX_UPLOAD_SIZE)."
                    )
                temporary.write(chunk)
            temporary.flush()
            return self.install(
                Path(temporary.name),
                origin=PluginSource.UPLOAD,
                reviewed=False,
                installed_by=installed_by,
            )

    # --- The store ----------------------------------------------------------------------

    def store_client(self) -> StoreClient:
        """
        Return a client for the plugin store.

        Raises
        ------
        PluginStoreError
            If the store is turned off (``MCMS_PLUGIN_STORE_URL = None``).
        """
        url = plugin_settings.store_url()
        if url is None:
            raise PluginStoreError(
                "The plugin store is turned off (MCMS_PLUGIN_STORE_URL is None)."
            )
        return StoreClient(url, timeout=plugin_settings.store_timeout())

    def store_index(self, *, refresh: bool = False) -> StoreIndex:
        """
        Return the store's index, kept for ``MCMS_PLUGIN_STORE_CACHE`` seconds.

        Raises
        ------
        PluginStoreError
            If the store cannot be reached or its index is invalid.
        """
        from django.core.cache import cache

        if not refresh:
            cached = cache.get(STORE_CACHE_KEY)
            if isinstance(cached, StoreIndex):
                return cached
        index = self.store_client().index()
        cache.set(STORE_CACHE_KEY, index, plugin_settings.store_cache_seconds())
        return index

    def install_from_store(
        self,
        identifier: str,
        *,
        version: str | None = None,
        installed_by: str = "",
        index: StoreIndex | None = None,
    ) -> PluginRecord:
        """
        Install a plugin from the store (reviewed), or update it to a release.

        The release (the latest unless ``version`` is given) is downloaded
        from GitHub at its pinned commit, and installed only if its
        identifier, version and files' digest are the ones the store lists.
        A new plugin starts off; an installed one is updated as by
        :meth:`install`.

        Raises
        ------
        PluginStoreError
            If the store does not list it, it cannot be downloaded, or what
            was downloaded is not what was reviewed.
        PluginInstallationError
            If the package is refused; nothing is installed.
        """
        client = self.store_client()
        index = index or self.store_index()
        listed = index.get(identifier)
        if listed is None:
            raise PluginStoreError(f"The store has no plugin '{identifier}'.")
        release = listed.latest if version is None else listed.release(version)
        if release is None:
            raise PluginStoreError(
                f"The store has no version {version} of {listed.name}."
            )
        if not release.compatible:
            raise PluginStoreError(
                f"{listed.name} {release.version} needs MCMS "
                f"{normalise(release.requires_mcms)}; this site runs MCMS "
                f"{running_version()}. Update MCMS first."
            )
        if self.repository.exists(identifier):
            installed = self.repository.get(identifier)
            if installed.version == release.version:
                raise PluginAlreadyInstalledError(
                    f"{installed.name} {installed.version} is already installed."
                )
            kept = {
                entry.version
                for entry in self.repository.versions(identifier)
                if entry.files_kept
            }
            if release.version in kept:
                raise self._explain_installed(
                    f"{installed.name} {release.version} is installed already."
                )

        archive = client.download(release)
        installer = self.installer()
        staging = installer.root / ".staging"
        staging.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            dir=staging, prefix="store-", suffix=".zip"
        ) as temporary:
            temporary.write(archive)
            temporary.flush()
            return self._install(
                Path(temporary.name),
                origin=PluginSource.STORE,
                reviewed=True,
                installed_by=installed_by,
                subdirectory=release.path,
                verify=_matches(identifier, release),
            )

    def cached_store_index(self) -> StoreIndex | None:
        """Return the store index if it is in the cache (never asks the store)."""
        from django.core.cache import cache

        cached = cache.get(STORE_CACHE_KEY)
        return cached if isinstance(cached, StoreIndex) else None

    def available_updates(self, index: StoreIndex | None = None) -> dict[str, str]:
        """
        Return, by identifier, the newer store version of installed plugins.

        Without ``index``, only a cached store index is used (so listing
        plugins never waits for the network).
        """
        index = index or self.cached_store_index()
        if index is None:
            return {}
        updates: dict[str, str] = {}
        for record in self.repository.all():
            listed = index.get(record.identifier)
            if listed is None:
                continue
            release = listed.latest
            latest = release.version
            if release.compatible and version_key(latest) > version_key(record.version):
                updates[record.identifier] = latest
        return updates

    # --- Versions -------------------------------------------------------------------------

    def versions(self, identifier: str) -> list[VersionRecord]:
        """Return a plugin's versions, newest first."""
        return self.repository.versions(identifier)

    def rollback(self, identifier: str, version: str | None = None) -> PluginRecord:
        """
        Make a kept earlier version the current one again.

        Without ``version``, the newest kept version other than the current
        one is used. The plugin stays on or off.

        Raises
        ------
        PluginNotFoundError
            If the plugin, or a kept version to go back to, is not there.
        PluginDependencyError
            If the plugin is on and that version needs a plugin that is not.
        PluginInstallationError
            If that version's files are missing or no longer valid.
        """
        current = self.repository.get(identifier)
        kept = [
            entry
            for entry in self.repository.versions(identifier)
            if entry.files_kept and entry.version != current.version
        ]
        if version is not None:
            kept = [entry for entry in kept if entry.version == version]
        if not kept:
            wanted = f"version {version}" if version else "earlier version"
            raise PluginNotFoundError(
                f"{current.name} has no {wanted} to roll back to."
            )
        target = kept[0]
        root = self.installer().root
        try:
            plugin = self.manifest_loader.load(root / identifier / target.version)
        except (PluginError, OSError) as error:
            raise PluginInstallationError(
                f"The files of {current.name} {target.version} are missing or "
                f"invalid: {error}"
            ) from error
        if current.active:
            self._require_dependencies(plugin, current.name)
        return self.repository.switch(plugin)

    def _prune(self, identifier: str) -> None:
        """Remove the files of versions beyond the newest ``MAX_KEPT_VERSIONS``."""
        current = self.repository.get(identifier).version
        kept = [
            entry for entry in self.repository.versions(identifier) if entry.files_kept
        ]
        others = [entry.version for entry in kept if entry.version != current]
        surplus = others[MAX_KEPT_VERSIONS - 1 :]
        if not surplus:
            return
        installer = self.installer()
        for version in surplus:
            installer.remove(identifier, version)
        self.repository.mark_removed(identifier, surplus)

    def uninstall(self, identifier: str) -> None:
        """
        Remove an installed plugin: its record and its files.

        Raises
        ------
        PluginDependencyError
            If an active plugin depends on it.
        PluginNotFoundError
            If it is not installed.
        """
        record = self.repository.get(identifier)
        self._refuse_if_needed(identifier, action="removed")
        self.repository.delete(identifier)
        root = plugin_settings.plugins_root()
        if root is not None:
            PluginInstaller(root).remove(identifier)
        self._forget(record)

    # --- Turning on and off ----------------------------------------------------------------

    def activate(self, identifier: str) -> None:
        """
        Turn an installed plugin on.

        Raises
        ------
        PluginDependencyError
            If a plugin it depends on is not on.
        PluginNotFoundError
            If it is not installed.
        """
        record = self.repository.get(identifier)
        root = plugin_settings.plugins_root()
        if root is None:
            raise PluginsNotConfiguredError("MCMS_PLUGINS_ROOT is not set.")
        try:
            plugin = self.manifest_loader.load(root / identifier / record.version)
        except (PluginError, OSError) as error:
            raise PluginInstallationError(
                f"The files of {record.name} {record.version} are missing or "
                f"invalid: {error}"
            ) from error
        self._require_dependencies(plugin, record.name)
        self.repository.set_active(identifier, True)

    def _require_dependencies(self, plugin: MCMSPlugin, name: str) -> None:
        """Raise PluginDependencyError if a plugin it depends on is not on."""
        missing = sorted(
            set(plugin.dependencies) - self.enabled_identifiers() - {plugin.identifier}
        )
        if missing:
            raise PluginDependencyError(
                f"{name} {plugin.version} needs these plugins to be on first: "
                + ", ".join(missing)
                + "."
            )

    def deactivate(self, identifier: str) -> None:
        """
        Turn an installed plugin off.

        Raises
        ------
        PluginDependencyError
            If an active plugin depends on it.
        """
        self.repository.get(identifier)
        self._refuse_if_needed(identifier, action="turned off")
        self.repository.set_active(identifier, False)

    def set_editor_assets_allowed(self, identifier: str, allowed: bool) -> None:
        """Allow (or stop) an unreviewed plugin's editor scripts and styles."""
        self.repository.set_editor_assets_allowed(identifier, allowed)

    def dependants(self, identifier: str) -> list[str]:
        """Return the identifiers of plugins that are on and depend on ``identifier``."""
        return sorted(
            enabled.plugin.identifier
            for enabled in self.enabled()
            if identifier in enabled.plugin.dependencies
        )

    def _refuse_if_needed(self, identifier: str, *, action: str) -> None:
        """Raise PluginDependencyError if a plugin that is on needs this one."""
        needed_by = self.dependants(identifier)
        if needed_by:
            raise PluginDependencyError(
                f"'{identifier}' cannot be {action}: "
                + ", ".join(needed_by)
                + (" depends on it." if len(needed_by) == 1 else " depend on it.")
            )

    def _forget(self, record: PluginRecord) -> None:
        """Drop a cached manifest."""
        self._manifests.pop((record.identifier, record.version, record.checksum), None)


def _matches(
    identifier: str, release: StoreRelease
) -> Callable[[MCMSPlugin, PackageSummary], None]:
    """Return a check that a downloaded plugin is the release the store lists."""

    def verify(plugin: MCMSPlugin, summary: PackageSummary) -> None:
        if plugin.identifier != identifier or plugin.version != release.version:
            raise PluginStoreError(
                f"The download is {plugin.identifier} {plugin.version}, but the store "
                f"lists {identifier} {release.version} at that commit."
            )
        if summary.digest != release.sha256:
            raise PluginStoreError(
                f"The files of {identifier} {release.version} are not the ones that "
                "were reviewed (their digest differs); it was not installed."
            )

    return verify


def _dependency_order(plugins: Iterable[EnabledPlugin]) -> list[EnabledPlugin]:
    """
    Return the plugins with each after the ones it depends on.

    The order is otherwise kept. A dependency that is not on, or a cycle, is
    ignored here (activation refuses missing dependencies).
    """
    by_identifier = {enabled.plugin.identifier: enabled for enabled in plugins}
    ordered: list[EnabledPlugin] = []
    placed: set[str] = set()
    visiting: set[str] = set()

    def place(identifier: str) -> None:
        if identifier in placed or identifier in visiting:
            return
        visiting.add(identifier)
        enabled = by_identifier[identifier]
        for dependency in enabled.plugin.dependencies:
            if dependency in by_identifier:
                place(dependency)
        visiting.discard(identifier)
        placed.add(identifier)
        ordered.append(enabled)

    for identifier in by_identifier:
        place(identifier)
    return ordered


__all__ = ["ASSET_URL_NAME", "EnabledPlugin", "PluginManager"]
