"""
Reading and checking a plugin's ``plugin.json``.

:class:`PluginManifestLoader` turns a plugin folder into an
:class:`~mcms.plugins.plugin.MCMSPlugin` only when the manifest is valid:
known keys, metadata of the right form and length, safe resource paths with
the right extension, every declared file present as a regular file (no
symbolic links), and a ``requires_mcms`` the running MCMS meets. The rest of the package is checked by
:mod:`mcms.plugins.package`.
"""

from __future__ import annotations

import json
import re
import stat
from pathlib import Path, PurePosixPath
from typing import Any, ClassVar, Final

from mcms.plugins.exceptions import PluginManifestError
from mcms.plugins.limits import (
    MAX_AUTHOR_LENGTH,
    MAX_DESCRIPTION_LENGTH,
    MAX_IDENTIFIER_LENGTH,
    MAX_MANIFEST_SIZE,
    MAX_NAME_LENGTH,
    MAX_RESOURCE_PATH_LENGTH,
    MAX_VERSION_LENGTH,
)
from mcms.plugins.plugin import RESOURCE_DIRECTORIES, RESOURCE_EXTENSIONS, MCMSPlugin
from mcms.plugins.requirements import check_requirement, parse_requirement
from mcms.plugins.setting_fields import parse_settings

#: Plugin identifiers: lower case letters, digits and ``_``, starting with a letter.
IDENTIFIER_PATTERN: Final[re.Pattern[str]] = re.compile(r"^[a-z][a-z0-9_]*$")

#: Plugin versions: ``MAJOR.MINOR.PATCH``.
VERSION_PATTERN: Final[re.Pattern[str]] = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$"
)


def is_valid_identifier(value: str) -> bool:
    """Whether ``value`` is a valid plugin identifier."""
    return len(value) <= MAX_IDENTIFIER_LENGTH and bool(
        IDENTIFIER_PATTERN.fullmatch(value)
    )


def is_valid_version(value: str) -> bool:
    """Whether ``value`` is a valid plugin version (``MAJOR.MINOR.PATCH``)."""
    return len(value) <= MAX_VERSION_LENGTH and bool(VERSION_PATTERN.fullmatch(value))


class PluginManifestLoader:
    """Load and validate plugin manifests."""

    MANIFEST_FILENAME: ClassVar[str] = "plugin.json"

    REQUIRED_FIELDS: ClassVar[frozenset[str]] = frozenset(
        {"identifier", "name", "version", "author", "description"}
    )

    RESOURCE_DIRECTORIES: ClassVar[dict[str, str]] = RESOURCE_DIRECTORIES

    ALLOWED_FIELDS: ClassVar[frozenset[str]] = (
        REQUIRED_FIELDS
        | frozenset(RESOURCE_DIRECTORIES)
        | {"dependencies", "settings", "requires_mcms"}
    )

    METADATA_LIMITS: ClassVar[dict[str, int]] = {
        "identifier": MAX_IDENTIFIER_LENGTH,
        "name": MAX_NAME_LENGTH,
        "version": MAX_VERSION_LENGTH,
        "author": MAX_AUTHOR_LENGTH,
        "description": MAX_DESCRIPTION_LENGTH,
    }

    IDENTIFIER_PATTERN: ClassVar[re.Pattern[str]] = IDENTIFIER_PATTERN
    VERSION_PATTERN: ClassVar[re.Pattern[str]] = VERSION_PATTERN

    def load(self, directory: Path) -> MCMSPlugin:
        """
        Load and validate the plugin in ``directory``.

        Raises
        ------
        PluginManifestError
            If the manifest or a declared resource is invalid, or the plugin
            needs another MCMS version; the message says what is wrong.
        """
        try:
            directory = Path(directory).resolve(strict=True)
        except OSError as error:
            raise PluginManifestError(
                f"Plugin folder not found: {directory}"
            ) from error

        if not directory.is_dir():
            raise PluginManifestError("Plugin source must be a directory.")

        data = self.read(directory / self.MANIFEST_FILENAME)

        self._validate_schema(data)
        self._validate_metadata(data)
        self._validate_dependencies(data)
        requires_mcms = self._validate_requirement(data)
        self._validate_resources(directory, data)
        check_requirement(requires_mcms, data["name"])

        return MCMSPlugin(
            identifier=data["identifier"],
            name=data["name"],
            version=data["version"],
            author=data["author"],
            description=data["description"],
            templates=list(data.get("templates", [])),
            js=list(data.get("js", [])),
            css=list(data.get("css", [])),
            editor_js=list(data.get("editor_js", [])),
            editor_css=list(data.get("editor_css", [])),
            dependencies=list(data.get("dependencies", [])),
            settings=parse_settings(data.get("settings")),
            requires_mcms=requires_mcms,
        )

    def read(self, manifest_path: Path) -> dict[str, Any]:
        """
        Read ``plugin.json`` as a JSON object (no other checks).

        Raises
        ------
        PluginManifestError
            If it is missing, too large, not UTF-8, not JSON, has duplicate
            keys or is not an object.
        """
        try:
            self._validate_regular_file(manifest_path)
        except FileNotFoundError as error:
            raise PluginManifestError("The package has no plugin.json.") from error

        try:
            with manifest_path.open("rb") as manifest_file:
                raw_manifest = manifest_file.read(MAX_MANIFEST_SIZE + 1)
        except OSError as error:
            raise PluginManifestError(
                f"Cannot read plugin manifest: {error}"
            ) from error

        if len(raw_manifest) > MAX_MANIFEST_SIZE:
            raise PluginManifestError(
                "Plugin manifest exceeds the maximum allowed size."
            )

        try:
            data = json.loads(
                raw_manifest.decode("utf-8"),
                object_pairs_hook=self._reject_duplicate_keys,
            )
        except PluginManifestError:
            raise
        except (UnicodeError, json.JSONDecodeError) as error:
            raise PluginManifestError(
                f"Cannot read plugin manifest: {error}"
            ) from error

        if not isinstance(data, dict):
            raise PluginManifestError("Plugin manifest must be a JSON object.")
        return data

    @staticmethod
    def _reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        """Build a JSON object, refusing duplicate keys."""
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in result:
                raise PluginManifestError(f"Duplicate manifest key: {key}")
            result[key] = value
        return result

    def _validate_schema(self, data: dict[str, Any]) -> None:
        """Refuse unknown keys and missing required keys."""
        unexpected = set(data) - self.ALLOWED_FIELDS
        missing = self.REQUIRED_FIELDS - set(data)

        if unexpected:
            raise PluginManifestError(
                f"Unexpected manifest fields: {sorted(unexpected)}"
            )
        if missing:
            raise PluginManifestError(f"Missing required fields: {sorted(missing)}")

    def _validate_metadata(self, data: dict[str, Any]) -> None:
        """Check the metadata: strings, trimmed, not too long, valid id and version."""
        for name, maximum_length in self.METADATA_LIMITS.items():
            value = data[name]

            if not isinstance(value, str):
                raise PluginManifestError(f"'{name}' must be a string.")
            if not value.strip():
                raise PluginManifestError(f"'{name}' cannot be empty.")
            if value != value.strip():
                raise PluginManifestError(
                    f"'{name}' cannot contain surrounding whitespace."
                )
            if len(value) > maximum_length:
                raise PluginManifestError(
                    f"'{name}' exceeds {maximum_length} characters."
                )

        if not self.IDENTIFIER_PATTERN.fullmatch(data["identifier"]):
            raise PluginManifestError(
                "Invalid plugin identifier: use lower case letters, digits and _, "
                "starting with a letter."
            )
        if not self.VERSION_PATTERN.fullmatch(data["version"]):
            raise PluginManifestError("Version must use MAJOR.MINOR.PATCH format.")

    @staticmethod
    def _validate_requirement(data: dict[str, Any]) -> str:
        """Check ``requires_mcms`` and return it (``""`` when absent)."""
        value = data.get("requires_mcms", "")
        if not isinstance(value, str):
            raise PluginManifestError(
                "'requires_mcms' must be a string, such as '>=0.3.0'."
            )
        try:
            parse_requirement(value)
        except ValueError as error:
            raise PluginManifestError(f"'requires_mcms': {error}.") from error
        return value.strip()

    def _validate_dependencies(self, data: dict[str, Any]) -> None:
        """Check the dependency list: valid, distinct identifiers, not itself."""
        dependencies = data.get("dependencies", [])

        if not isinstance(dependencies, list):
            raise PluginManifestError("'dependencies' must be a list.")

        seen: set[str] = set()
        for dependency in dependencies:
            if not isinstance(dependency, str):
                raise PluginManifestError("Dependency identifiers must be strings.")
            if len(dependency) > MAX_IDENTIFIER_LENGTH:
                raise PluginManifestError("Dependency identifier is too long.")
            if not self.IDENTIFIER_PATTERN.fullmatch(dependency):
                raise PluginManifestError(
                    f"Invalid dependency identifier: {dependency}"
                )
            if dependency == data["identifier"]:
                raise PluginManifestError("A plugin cannot depend on itself.")
            if dependency in seen:
                raise PluginManifestError(f"Duplicate dependency: {dependency}")
            seen.add(dependency)

    def _validate_resources(self, directory: Path, data: dict[str, Any]) -> None:
        """Check every declared resource: safe path, right extension, a regular file."""
        for kind, resource_directory in self.RESOURCE_DIRECTORIES.items():
            filenames = data.get(kind, [])

            if not isinstance(filenames, list):
                raise PluginManifestError(f"'{kind}' must be a list.")

            seen: set[str] = set()
            resource_root = directory / resource_directory

            for filename in filenames:
                if not isinstance(filename, str):
                    raise PluginManifestError(f"Invalid filename in '{kind}'.")

                if (
                    not filename
                    or len(filename) > MAX_RESOURCE_PATH_LENGTH
                    or "\\" in filename
                    or "\x00" in filename
                ):
                    raise PluginManifestError(f"Invalid resource path: {filename!r}")

                path = PurePosixPath(filename)

                if path.is_absolute() or any(
                    part in ("", ".", "..") for part in filename.split("/")
                ):
                    raise PluginManifestError(f"Unsafe resource path: {filename}")

                if not filename.lower().endswith(RESOURCE_EXTENSIONS[kind]):
                    allowed = ", ".join(RESOURCE_EXTENSIONS[kind])
                    raise PluginManifestError(
                        f"'{filename}' in '{kind}' must end with {allowed}."
                    )

                if filename in seen:
                    raise PluginManifestError(f"Duplicate resource: {filename}")
                seen.add(filename)

                self._validate_resource_file(
                    directory, resource_root, resource_root.joinpath(*path.parts)
                )

    def _validate_resource_file(
        self, plugin_root: Path, resource_root: Path, target: Path
    ) -> None:
        """Check that a resource is a regular file inside its folder (no links)."""
        if not resource_root.is_relative_to(plugin_root):
            raise PluginManifestError("Resource directory escapes plugin root.")

        try:
            # Every folder from the plugin root down, without following links.
            current = plugin_root
            for part in resource_root.relative_to(plugin_root).parts:
                current = current / part
                self._validate_regular_file(current, allow_directory=True)
            for part in target.relative_to(resource_root).parts[:-1]:
                current = current / part
                self._validate_regular_file(current, allow_directory=True)
            self._validate_regular_file(target)
        except FileNotFoundError as error:
            relative = target.relative_to(plugin_root).as_posix()
            raise PluginManifestError(f"Missing resource: {relative}") from error

    @staticmethod
    def _validate_regular_file(path: Path, allow_directory: bool = False) -> None:
        """
        Refuse symbolic links and anything but a regular file (or folder).

        Raises
        ------
        FileNotFoundError
            If ``path`` does not exist.
        PluginManifestError
            If it is a link or another kind of entry.
        """
        mode = path.lstat().st_mode

        if stat.S_ISLNK(mode):
            raise PluginManifestError(f"Symbolic links are not allowed: {path.name}")
        if allow_directory and stat.S_ISDIR(mode):
            return
        if not stat.S_ISREG(mode):
            raise PluginManifestError(f"Expected a regular file: {path.name}")
