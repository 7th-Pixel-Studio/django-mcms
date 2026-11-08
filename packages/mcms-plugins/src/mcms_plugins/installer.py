"""Secure installation of MCMS plugin packages."""

import hashlib
import os
import shutil
import stat
import tempfile
import zipfile

from pathlib import Path, PurePosixPath

from mcms_plugins.plugin import MCMSPlugin
from mcms_plugins.exceptions import (
    PluginAlreadyInstalledError,
    PluginInstallationError,
    PluginManifestError
)

from mcms_plugins.limits import (
    MAX_PLUGIN_FILES,
    MAX_PLUGIN_FILE_SIZE,
    MAX_PLUGIN_TOTAL_SIZE,
)
from mcms_plugins.manifest import PluginManifestLoader


class PluginInstaller:
    """Install plugins from ZIP archives or directories."""

    MAX_COMPRESSION_RATIO = 100

    CHUNK_SIZE = 64 * 1024

    def __init__(self, root: Path) -> None:
        """Initialize the installer."""

        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)

        self.manifest_loader = PluginManifestLoader()

    def set_static_roots(self, static_root: Path, editor_static_root: Path):
        self.static_root = static_root
        self.editor_static_root = editor_static_root

    def install(self, source: Path) -> MCMSPlugin:
        """Validate and install a plugin package."""

        source = Path(source)

        if source.is_symlink():
            raise PluginInstallationError(
                "Plugin source cannot be a symbolic link."
            )

        if not source.exists():
            raise PluginInstallationError(
                f"Plugin source does not exist: {source}"
            )

        with tempfile.TemporaryDirectory(
            prefix=".mcms-install-",
            dir=self.root,
        ) as temporary_directory:

            staging_root = Path(temporary_directory)
            staging_plugin = staging_root / "plugin"

            staging_plugin.mkdir()

            try:
                if source.is_dir():
                    self._copy_directory(
                        source,
                        staging_plugin,
                    )

                elif source.is_file():
                    if not zipfile.is_zipfile(source):
                        raise PluginInstallationError(
                            "Plugin archive must be a valid ZIP file."
                        )

                    self._extract_zip(
                        source,
                        staging_plugin,
                    )

                else:
                    raise PluginInstallationError(
                        "Plugin source must be a directory or ZIP file."
                    )

                plugin = self.manifest_loader.load(
                    staging_plugin
                )

                self._publish(
                    staging_plugin,
                    plugin,
                )

                from mcms_plugins.repository import PluginRepository
                PluginRepository().install(plugin)

                return plugin

            except PluginInstallationError:
                raise

            except Exception as exc:
                raise PluginInstallationError(
                    f"Plugin installation failed: {exc}"
                ) from exc

    def uninstall(
        self,
        identifier
    ):
        print(f"Uninstalling {identifier}")
        static_path: Path = self.static_root / identifier
        editor_static_path: Path = self.editor_static_root / identifier
        plugin_path: Path = self.root / identifier

        if static_path.is_dir():
            for dirpath, subdirs, filenames in static_path.walk(top_down=False):
                print("Deleting ", filenames)
                for filename in filenames:
                    full_file_location = dirpath / filename
                    full_file_location.unlink()
                for subdir in subdirs:
                    full_subdir_location = dirpath / subdir
                    full_subdir_location.rmdir()

            static_path.rmdir()

        if editor_static_path.is_dir():
            for dirpath, subdirs, filenames in editor_static_path.walk(top_down=False):
                for filename in filenames:
                    full_file_location = dirpath / filename
                    full_file_location.unlink()
                for subdir in subdirs:
                    full_subdir_location = dirpath / subdir
                    full_subdir_location.rmdir()

            editor_static_path.rmdir()

        # if plugin_path.is_dir():
        #     for dirpath, subdirs, filenames in plugin_path.walk():
        #         for filename in filenames:
        #             full_file_location = dirpath / filename
        #             full_file_location.unlink()
        #         for subdir in subdirs:
        #             full_subdir_location = dirpath / subdir
        #             full_subdir_location.rmdir()
        #     plugin_path.rmdir()
        
        from mcms_plugins.repository import PluginRepository
        PluginRepository().uninstall(identifier)

    def _copy_directory(
        self,
        source: Path,
        destination: Path,
    ) -> None:
        """Copy a local plugin directory into staging safely."""

        source = source.resolve(strict=True)

        if not source.is_dir():
            raise PluginInstallationError(
                "Plugin source must be a directory."
            )

        file_count = 0
        total_size = 0

        for current_root, directories, filenames in os.walk(
            source,
            topdown=True,
            followlinks=False,
        ):
            current = Path(current_root)

            # Reject symlinked directories.
            for directory in directories:
                path = current / directory

                if path.is_symlink():
                    raise PluginInstallationError(
                        f"Symbolic link not allowed: {path}"
                    )

                if not stat.S_ISDIR(path.lstat().st_mode):
                    raise PluginInstallationError(
                        f"Invalid directory entry: {path}"
                    )

            relative = current.relative_to(source)
            target_directory = destination / relative

            target_directory.mkdir(
                parents=True,
                exist_ok=True,
            )

            for filename in filenames:
                file_count += 1

                if file_count > MAX_PLUGIN_FILES:
                    raise PluginInstallationError(
                        "Plugin contains too many files."
                    )

                source_file = current / filename

                if source_file.is_symlink():
                    raise PluginInstallationError(
                        f"Symbolic link not allowed: {source_file}"
                    )

                source_stat = source_file.lstat()

                if not stat.S_ISREG(source_stat.st_mode):
                    raise PluginInstallationError(
                        f"Unsupported filesystem entry: {source_file}"
                    )

                if source_stat.st_size > MAX_PLUGIN_FILE_SIZE:
                    raise PluginInstallationError(
                        f"File exceeds size limit: {filename}"
                    )

                total_size += source_stat.st_size

                if total_size > MAX_PLUGIN_TOTAL_SIZE:
                    raise PluginInstallationError(
                        "Plugin exceeds total size limit."
                    )

                target_file = target_directory / filename

                self._copy_file(
                    source_file,
                    target_file,
                    source_stat,
                )

    def _copy_file(
        self,
        source: Path,
        destination: Path,
        original_stat: os.stat_result,
    ) -> None:
        """Copy and verify an individual source file."""

        digest_before = self._hash_file(source)

        current_stat = source.lstat()

        if (
            current_stat.st_ino != original_stat.st_ino
            or current_stat.st_dev != original_stat.st_dev
            or current_stat.st_size != original_stat.st_size
        ):
            raise PluginInstallationError(
                f"Source file changed during installation: {source}"
            )

        with source.open("rb") as source_file:
            with destination.open("xb") as target_file:
                shutil.copyfileobj(
                    source_file,
                    target_file,
                    self.CHUNK_SIZE,
                )

        if self._hash_file(source) != digest_before:
            destination.unlink(missing_ok=True)

            raise PluginInstallationError(
                f"Source file changed during copying: {source}"
            )

    @staticmethod
    def _hash_file(path: Path) -> str:
        """Calculate a SHA-256 digest for a file."""

        digest = hashlib.sha256()

        with path.open("rb") as file:
            for chunk in iter(
                lambda: file.read(64 * 1024),
                b"",
            ):
                digest.update(chunk)

        return digest.hexdigest()

    def _extract_zip(
        self,
        archive_path: Path,
        destination: Path,
    ) -> None:
        """Validate and safely extract a ZIP archive."""

        total_size = 0
        file_count = 0

        entries: dict[str, zipfile.ZipInfo] = {}

        try:
            with zipfile.ZipFile(archive_path) as archive:

                if len(archive.infolist()) > MAX_PLUGIN_FILES:
                    raise PluginInstallationError(
                        "Plugin archive contains too many entries."
                    )

                # First pass: validate all entries.
                for entry in archive.infolist():
                    name = entry.filename

                    if not name or "\x00" in name or "\\" in name:
                        raise PluginInstallationError(
                            f"Invalid ZIP path: {name!r}"
                        )

                    path = PurePosixPath(name)

                    parts = name.rstrip("/").split("/")

                    if (
                        path.is_absolute()
                        or any(
                            part in ("", ".", "..")
                            for part in parts
                        )
                    ):
                        raise PluginInstallationError(
                            f"Unsafe ZIP path: {name}"
                        )

                    normalized = "/".join(parts)

                    if normalized in entries:
                        raise PluginInstallationError(
                            f"Duplicate ZIP entry: {name}"
                        )

                    entries[normalized] = entry

                    mode = entry.external_attr >> 16
                    file_type = stat.S_IFMT(mode)

                    is_directory = entry.is_dir()

                    if file_type not in (
                        0,
                        stat.S_IFREG,
                        stat.S_IFDIR,
                    ):
                        raise PluginInstallationError(
                            f"Unsupported ZIP entry type: {name}"
                        )

                    if is_directory and file_type == stat.S_IFREG:
                        raise PluginInstallationError(
                            f"Invalid directory entry: {name}"
                        )

                    if not is_directory and file_type == stat.S_IFDIR:
                        raise PluginInstallationError(
                            f"Invalid file entry: {name}"
                        )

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

                        ratio = (
                            entry.file_size / entry.compress_size
                        )

                        if ratio > self.MAX_COMPRESSION_RATIO:
                            raise PluginInstallationError(
                                f"Suspicious compression ratio: {name}"
                            )

                self._validate_archive_layout(entries)

                # Second pass: extract validated entries.
                actual_total = 0

                for name, entry in entries.items():
                    target = destination.joinpath(
                        *PurePosixPath(name).parts
                    )

                    if entry.is_dir():
                        target.mkdir(
                            parents=True,
                            exist_ok=True,
                        )
                        continue

                    target.parent.mkdir(
                        parents=True,
                        exist_ok=True,
                    )

                    actual_file_size = 0

                    with archive.open(entry) as source_file:
                        with target.open("xb") as target_file:

                            while True:
                                chunk = source_file.read(
                                    self.CHUNK_SIZE
                                )

                                if not chunk:
                                    break

                                actual_file_size += len(chunk)
                                actual_total += len(chunk)

                                if (
                                    actual_file_size
                                    > MAX_PLUGIN_FILE_SIZE
                                    or actual_total
                                    > MAX_PLUGIN_TOTAL_SIZE
                                ):
                                    raise PluginInstallationError(
                                        "Extracted archive exceeds size limits."
                                    )

                                target_file.write(chunk)

                    if actual_file_size != entry.file_size:
                        raise PluginInstallationError(
                            f"ZIP size mismatch: {name}"
                        )

        except PluginInstallationError:
            raise

        except (
            OSError,
            zipfile.BadZipFile,
            RuntimeError,
            EOFError,
        ) as exc:
            raise PluginInstallationError(
                f"Could not extract plugin archive: {exc}"
            ) from exc

    @staticmethod
    def _validate_archive_layout(
        entries: dict[str, zipfile.ZipInfo],
    ) -> None:
        """Reject conflicting file and directory entries."""

        files = {
            name
            for name, entry in entries.items()
            if not entry.is_dir()
        }

        for name in entries:
            parts = PurePosixPath(name).parts

            for index in range(1, len(parts)):
                parent = "/".join(parts[:index])

                if parent in files:
                    raise PluginInstallationError(
                        f"File/directory collision: {parent}"
                    )

    def _publish(
        self,
        staging_plugin: Path,
        plugin: MCMSPlugin,
    ) -> None:
        """Atomically publish a validated plugin version."""


        plugin_directory = self.root / plugin.identifier

        plugin_directory.mkdir(
            parents=True,
            exist_ok=True,
        )

        if plugin_directory.is_symlink():
            raise PluginInstallationError(
                "Plugin installation directory cannot be a symbolic link."
            )
        
        destination = plugin_directory / plugin.version
        lock_path = plugin_directory / (
            f".{plugin.version}.installing"
        )

        # Reserve this version to prevent concurrent installers
        # from publishing the same version simultaneously.
        try:
            descriptor = os.open(
                lock_path,
                os.O_CREAT | os.O_EXCL | os.O_WRONLY,
                0o600,
            )
        except FileExistsError as exc:
            raise PluginAlreadyInstalledError(
                f"Installation already in progress for "
                f"{plugin.identifier} {plugin.version}."
            ) from exc

        try:
            os.close(descriptor)

            if destination.exists() or destination.is_symlink():
                raise PluginAlreadyInstalledError(
                    f"{plugin.identifier} {plugin.version} "
                    "is already installed."
                )

            # Both directories reside on the same filesystem.
            staging_plugin.rename(destination)

        except OSError as exc:
            raise PluginInstallationError(
                f"Could not publish plugin: {exc}"
            ) from exc

        finally:
            lock_path.unlink(missing_ok=True)