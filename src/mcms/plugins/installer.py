"""
Installing plugin packages safely.

:class:`PluginInstaller` puts a package (a ZIP or a folder) under its root as
``<root>/<identifier>/<version>/``, and only once the package has passed every
check, so nothing half-installed is ever visible:

1. The package is extracted (or copied) into a staging folder inside the root,
   refusing unsafe paths, links, special files, encrypted entries, too many or
   too large files, and suspicious compression (ZIP bombs).
2. A package wrapped in a single folder (as GitHub and most ZIP tools make
   them) is unwrapped; ``__MACOSX`` folders and ``.DS_Store`` files are left out.
3. The manifest (:mod:`mcms.plugins.manifest`) and the whole package
   (:mod:`mcms.plugins.package`) are checked.
4. The staging folder is renamed into place (same file system, so atomic).

The installer only handles files; :class:`~mcms.plugins.manager.PluginManager`
records installed plugins in the database.
"""

from __future__ import annotations

import hashlib
import os
import shutil
import stat
import tempfile
import zipfile
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import ClassVar

from mcms.plugins.exceptions import (
    PluginAlreadyInstalledError,
    PluginInstallationError,
    PluginManifestError,
)
from mcms.plugins.limits import (
    MAX_PLUGIN_FILE_SIZE,
    MAX_PLUGIN_FILES,
    MAX_PLUGIN_TOTAL_SIZE,
)
from mcms.plugins.manifest import (
    PluginManifestLoader,
    is_valid_identifier,
    is_valid_version,
)
from mcms.plugins.package import (
    IGNORED_FILES,
    IGNORED_VCS,
    PackageSummary,
    check_package,
)
from mcms.plugins.plugin import MCMSPlugin

#: Folder (inside the root) where packages are prepared before publishing.
STAGING_DIRECTORY = ".staging"


@dataclass(frozen=True, slots=True)
class InstalledPackage:
    """A package the installer has published."""

    plugin: MCMSPlugin
    summary: PackageSummary
    path: Path


def file_digest(path: Path) -> str:
    """Return the SHA-256 of a file, in hex."""
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(64 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


class PluginInstaller:
    """Install plugin packages under ``root``."""

    #: Largest ratio of a ZIP entry's size to its compressed size.
    MAX_COMPRESSION_RATIO: ClassVar[int] = 100

    CHUNK_SIZE: ClassVar[int] = 64 * 1024

    def __init__(self, root: Path, *, reserved: Iterable[str] = ()) -> None:
        """
        Create an installer for ``root`` (created if missing).

        ``reserved`` lists identifiers that cannot be installed (the plugins
        that ship with MCMS).
        """
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.reserved = frozenset(reserved)
        self.manifest_loader = PluginManifestLoader()

    # --- Installing ----------------------------------------------------------

    def install(
        self,
        source: Path,
        *,
        subdirectory: str = "",
        verify: Callable[[MCMSPlugin, PackageSummary], None] | None = None,
    ) -> InstalledPackage:
        """
        Check and install the package at ``source`` (a ZIP file or a folder).

        ``subdirectory`` is the plugin's folder inside the package (a plugin
        in a sub-folder of a repository). ``verify`` is called with the
        checked plugin before it is published; it raises to refuse it.

        Raises
        ------
        PluginAlreadyInstalledError
            If this version of the plugin is already installed.
        PluginInstallationError
            If the package is unsafe or invalid (the message says why);
            nothing is installed.
        """
        source = Path(source)

        if source.is_symlink():
            raise PluginInstallationError("Plugin source cannot be a symbolic link.")
        if not source.exists():
            raise PluginInstallationError(f"Plugin source does not exist: {source}")

        staging_parent = self.root / STAGING_DIRECTORY
        staging_parent.mkdir(exist_ok=True)

        with tempfile.TemporaryDirectory(
            prefix="install-", dir=staging_parent
        ) as temporary_directory:
            extracted = Path(temporary_directory) / "package"
            extracted.mkdir()

            try:
                if source.is_dir():
                    self._copy_directory(source, extracted)
                elif source.is_file():
                    if not zipfile.is_zipfile(source):
                        raise PluginInstallationError(
                            "Plugin archive must be a valid ZIP file."
                        )
                    self._extract_zip(source, extracted)
                else:
                    raise PluginInstallationError(
                        "Plugin source must be a directory or ZIP file."
                    )

                package = self._package_root(extracted, subdirectory)
                plugin = self.manifest_loader.load(package)
                if plugin.identifier in self.reserved:
                    raise PluginInstallationError(
                        f"'{plugin.identifier}' is a plugin that ships with MCMS; "
                        "it cannot be installed or replaced."
                    )
                summary = check_package(package, plugin)
                if verify is not None:
                    verify(plugin, summary)
                path = self._publish(package, plugin)
                return InstalledPackage(plugin=plugin, summary=summary, path=path)

            except PluginInstallationError:
                raise
            except PluginManifestError as error:
                raise PluginInstallationError(str(error)) from error
            except OSError as error:
                raise PluginInstallationError(
                    f"Plugin installation failed: {error}"
                ) from error
            # Other plugin errors (e.g. from ``verify``) keep their type.

    def path_of(self, identifier: str, version: str) -> Path:
        """
        Return the folder of an installed plugin version (it may not exist).

        Raises
        ------
        PluginInstallationError
            If the identifier or version is not valid (so never a path
            outside the root).
        """
        if not is_valid_identifier(identifier) or not is_valid_version(version):
            raise PluginInstallationError(
                f"Invalid plugin identifier or version: {identifier!r} {version!r}"
            )
        return self.root / identifier / version

    def remove(self, identifier: str, version: str | None = None) -> None:
        """
        Delete the files of one installed version, or of every version.

        Nothing outside the root is ever touched: the identifier and version
        are validated, and links are refused.
        """
        if not is_valid_identifier(identifier):
            raise PluginInstallationError(f"Invalid plugin identifier: {identifier!r}")
        plugin_directory = self.root / identifier
        target = (
            plugin_directory if version is None else self.path_of(identifier, version)
        )
        if not target.exists() and not target.is_symlink():
            return
        for path in (plugin_directory, target):
            if path.is_symlink():
                raise PluginInstallationError(f"Refusing to remove a link: {path}")
        shutil.rmtree(target)
        if version is not None and plugin_directory.is_dir():
            try:
                plugin_directory.rmdir()  # only if no other version is left
            except OSError:
                pass

    # --- Package folders -------------------------------------------------------

    def _package_root(self, extracted: Path, subdirectory: str = "") -> Path:
        """
        Return the folder holding ``plugin.json``.

        A package wrapped in a single folder is unwrapped first; then
        ``subdirectory`` (a safe relative path) is followed.
        """
        base = extracted
        if not (extracted / PluginManifestLoader.MANIFEST_FILENAME).exists():
            entries = [
                entry
                for entry in extracted.iterdir()
                if entry.name not in IGNORED_FILES
            ]
            if (
                len(entries) == 1
                and entries[0].is_dir()
                and not entries[0].is_symlink()
            ):
                base = entries[0]

        root = base
        subdirectory = subdirectory.strip("/")
        if subdirectory:
            parts = subdirectory.split("/")
            if "\\" in subdirectory or any(part in ("", ".", "..") for part in parts):
                raise PluginInstallationError(
                    f"Invalid plugin folder: {subdirectory!r}"
                )
            for part in parts:
                root = root / part
                if root.is_symlink() or not root.is_dir():
                    raise PluginInstallationError(
                        f"The package has no folder {subdirectory!r}."
                    )

        if not (root / PluginManifestLoader.MANIFEST_FILENAME).is_file():
            where = (
                f"in {subdirectory!r}"
                if subdirectory
                else ("at its top level (or inside a single folder)")
            )
            hint = ""
            if not subdirectory:
                inside = sorted(
                    entry.name
                    for entry in base.iterdir()
                    if entry.is_dir()
                    and not entry.is_symlink()
                    and (entry / PluginManifestLoader.MANIFEST_FILENAME).is_file()
                )
                if inside:
                    hint = (
                        f" It is in the folder {inside[0]!r}: name that folder "
                        f"(--path {inside[0]} on the command line, "
                        f'"path": "{inside[0]}" in the store).'
                    )
            raise PluginInstallationError(
                f"The package has no plugin.json {where}.{hint}"
            )
        return root

    def _copy_directory(self, source: Path, destination: Path) -> None:
        """Copy a local plugin folder into staging, refusing links and special files."""
        source = source.resolve(strict=True)

        if not source.is_dir():
            raise PluginInstallationError("Plugin source must be a directory.")

        file_count = 0
        total_size = 0

        for current_root, directories, filenames in os.walk(
            source, topdown=True, followlinks=False
        ):
            current = Path(current_root)
            # Never copy version-control data (a clone's .git folder).
            directories[:] = [name for name in directories if name not in IGNORED_VCS]

            for directory in directories:
                path = current / directory
                if path.is_symlink():
                    raise PluginInstallationError(
                        f"Symbolic link not allowed: {directory}"
                    )
                if not stat.S_ISDIR(path.lstat().st_mode):
                    raise PluginInstallationError(
                        f"Invalid directory entry: {directory}"
                    )

            target_directory = destination / current.relative_to(source)
            target_directory.mkdir(parents=True, exist_ok=True)

            for filename in filenames:
                if filename in IGNORED_VCS:
                    continue
                file_count += 1
                if file_count > MAX_PLUGIN_FILES:
                    raise PluginInstallationError("Plugin contains too many files.")

                source_file = current / filename
                if source_file.is_symlink():
                    raise PluginInstallationError(
                        f"Symbolic link not allowed: {filename}"
                    )

                source_stat = source_file.lstat()
                if not stat.S_ISREG(source_stat.st_mode):
                    raise PluginInstallationError(
                        f"Unsupported filesystem entry: {filename}"
                    )
                if source_stat.st_size > MAX_PLUGIN_FILE_SIZE:
                    raise PluginInstallationError(
                        f"File exceeds size limit: {filename}"
                    )

                total_size += source_stat.st_size
                if total_size > MAX_PLUGIN_TOTAL_SIZE:
                    raise PluginInstallationError("Plugin exceeds total size limit.")

                self._copy_file(source_file, target_directory / filename, source_stat)

    def _copy_file(
        self, source: Path, destination: Path, original_stat: os.stat_result
    ) -> None:
        """Copy one file, refusing it if it changes while being copied."""
        digest_before = file_digest(source)

        current_stat = source.lstat()
        if (
            current_stat.st_ino != original_stat.st_ino
            or current_stat.st_dev != original_stat.st_dev
            or current_stat.st_size != original_stat.st_size
        ):
            raise PluginInstallationError(
                f"Source file changed during installation: {source.name}"
            )

        with source.open("rb") as source_file, destination.open("xb") as target_file:
            shutil.copyfileobj(source_file, target_file, self.CHUNK_SIZE)

        if file_digest(source) != digest_before:
            destination.unlink(missing_ok=True)
            raise PluginInstallationError(
                f"Source file changed during copying: {source.name}"
            )

    # --- ZIP archives ------------------------------------------------------------

    @staticmethod
    def _skipped(name: str) -> bool:
        """Whether a ZIP entry is clutter to leave out (OS files, version control)."""
        parts = name.rstrip("/").split("/")
        return (
            parts[0] == "__MACOSX"
            or parts[-1] in IGNORED_FILES
            or any(part in IGNORED_VCS for part in parts)
        )

    def _extract_zip(self, archive_path: Path, destination: Path) -> None:
        """Check every entry of a ZIP archive, then extract it."""
        total_size = 0
        file_count = 0
        entries: dict[str, zipfile.ZipInfo] = {}

        try:
            with zipfile.ZipFile(archive_path) as archive:
                if len(archive.infolist()) > MAX_PLUGIN_FILES * 2:
                    raise PluginInstallationError(
                        "Plugin archive contains too many entries."
                    )

                # First pass: check every entry.
                for entry in archive.infolist():
                    name = entry.filename

                    if not name or "\x00" in name or "\\" in name:
                        raise PluginInstallationError(f"Invalid ZIP path: {name!r}")

                    parts = name.rstrip("/").split("/")
                    if PurePosixPath(name).is_absolute() or any(
                        part in ("", ".", "..") for part in parts
                    ):
                        raise PluginInstallationError(f"Unsafe ZIP path: {name}")

                    if self._skipped(name):
                        continue

                    normalized = "/".join(parts)
                    if normalized in entries:
                        raise PluginInstallationError(f"Duplicate ZIP entry: {name}")
                    entries[normalized] = entry

                    file_type = stat.S_IFMT(entry.external_attr >> 16)
                    is_directory = entry.is_dir()

                    if file_type not in (0, stat.S_IFREG, stat.S_IFDIR):
                        raise PluginInstallationError(
                            f"Unsupported ZIP entry type (links are not allowed): {name}"
                        )
                    if is_directory and file_type == stat.S_IFREG:
                        raise PluginInstallationError(
                            f"Invalid directory entry: {name}"
                        )
                    if not is_directory and file_type == stat.S_IFDIR:
                        raise PluginInstallationError(f"Invalid file entry: {name}")
                    if entry.flag_bits & 0x1:
                        raise PluginInstallationError(
                            "Encrypted ZIP entries are unsupported."
                        )

                    if is_directory:
                        if entry.file_size != 0:
                            raise PluginInstallationError(
                                f"Invalid directory size: {name}"
                            )
                        continue

                    file_count += 1
                    if file_count > MAX_PLUGIN_FILES:
                        raise PluginInstallationError(
                            "Plugin archive contains too many files."
                        )
                    if entry.file_size > MAX_PLUGIN_FILE_SIZE:
                        raise PluginInstallationError(
                            f"File exceeds size limit: {name}"
                        )

                    total_size += entry.file_size
                    if total_size > MAX_PLUGIN_TOTAL_SIZE:
                        raise PluginInstallationError(
                            "Plugin archive exceeds total size limit."
                        )

                    if entry.file_size:
                        if entry.compress_size == 0:
                            raise PluginInstallationError(
                                f"Invalid compression size: {name}"
                            )
                        if (
                            entry.file_size / entry.compress_size
                            > self.MAX_COMPRESSION_RATIO
                        ):
                            raise PluginInstallationError(
                                f"Suspicious compression ratio: {name}"
                            )

                self._validate_archive_layout(entries)

                # Second pass: extract, counting the bytes actually written.
                actual_total = 0
                for name, entry in entries.items():
                    target = destination.joinpath(*PurePosixPath(name).parts)

                    if entry.is_dir():
                        target.mkdir(parents=True, exist_ok=True)
                        continue

                    target.parent.mkdir(parents=True, exist_ok=True)
                    actual_file_size = 0

                    with (
                        archive.open(entry) as source_file,
                        target.open("xb") as target_file,
                    ):
                        while chunk := source_file.read(self.CHUNK_SIZE):
                            actual_file_size += len(chunk)
                            actual_total += len(chunk)
                            if (
                                actual_file_size > MAX_PLUGIN_FILE_SIZE
                                or actual_total > MAX_PLUGIN_TOTAL_SIZE
                            ):
                                raise PluginInstallationError(
                                    "Extracted archive exceeds size limits."
                                )
                            target_file.write(chunk)

                    if actual_file_size != entry.file_size:
                        raise PluginInstallationError(f"ZIP size mismatch: {name}")

        except PluginInstallationError:
            raise
        except (OSError, zipfile.BadZipFile, RuntimeError, EOFError) as error:
            raise PluginInstallationError(
                f"Could not extract plugin archive: {error}"
            ) from error

    @staticmethod
    def _validate_archive_layout(entries: dict[str, zipfile.ZipInfo]) -> None:
        """Refuse a file that is also the parent folder of another entry."""
        files = {name for name, entry in entries.items() if not entry.is_dir()}
        for name in entries:
            parts = PurePosixPath(name).parts
            for index in range(1, len(parts)):
                parent = "/".join(parts[:index])
                if parent in files:
                    raise PluginInstallationError(f"File/directory collision: {parent}")

    # --- Publishing ---------------------------------------------------------------

    def _publish(self, package: Path, plugin: MCMSPlugin) -> Path:
        """Move a checked package to ``<root>/<identifier>/<version>`` (atomically)."""
        plugin_directory = self.root / plugin.identifier
        if plugin_directory.is_symlink():
            raise PluginInstallationError(
                "Plugin installation directory cannot be a symbolic link."
            )
        plugin_directory.mkdir(parents=True, exist_ok=True)

        destination = plugin_directory / plugin.version
        lock_path = plugin_directory / f".{plugin.version}.installing"

        # Reserve this version so two installs cannot publish it at once.
        try:
            descriptor = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError as error:
            raise PluginAlreadyInstalledError(
                f"Installation already in progress for "
                f"{plugin.identifier} {plugin.version}."
            ) from error

        try:
            os.close(descriptor)
            if destination.exists() or destination.is_symlink():
                raise PluginAlreadyInstalledError(
                    f"{plugin.identifier} {plugin.version} is already installed."
                )
            # Staging is inside the root: the same file system, so atomic.
            package.rename(destination)
        except OSError as error:
            raise PluginInstallationError(
                f"Could not publish plugin: {error}"
            ) from error
        finally:
            lock_path.unlink(missing_ok=True)
        return destination
