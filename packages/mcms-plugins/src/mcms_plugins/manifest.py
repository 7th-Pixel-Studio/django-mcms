"""Manifest loading and validation for MCMS plugins."""

import json
import re

from pathlib import Path, PurePosixPath
from typing import Any

from mcms_plugins.plugin import MCMSPlugin
from mcms_plugins.exceptions import PluginManifestError
from mcms_plugins.limits import (
    MAX_AUTHOR_LENGTH,
    MAX_DESCRIPTION_LENGTH,
    MAX_IDENTIFIER_LENGTH,
    MAX_MANIFEST_SIZE,
    MAX_NAME_LENGTH,
    MAX_RESOURCE_PATH_LENGTH,
    MAX_VERSION_LENGTH,
)


class PluginManifestLoader:
    """Load and validate MCMS plugin manifests."""

    MANIFEST_FILENAME = "plugin.json"

    REQUIRED_FIELDS = {
        "identifier",
        "name",
        "version",
        "author",
        "description",
    }

    RESOURCE_DIRECTORIES = {
        "templates": "templates",
        "js": "js",
        "css": "css",
        "editor_js": "editor/js",
        "editor_css": "editor/css",
    }

    ALLOWED_FIELDS = (
        REQUIRED_FIELDS
        | set(RESOURCE_DIRECTORIES)
        | {"dependencies"}
    )

    METADATA_LIMITS = {
        "identifier": MAX_IDENTIFIER_LENGTH,
        "name": MAX_NAME_LENGTH,
        "version": MAX_VERSION_LENGTH,
        "author": MAX_AUTHOR_LENGTH,
        "description": MAX_DESCRIPTION_LENGTH,
    }

    IDENTIFIER_PATTERN = re.compile(
        r"^[a-z][a-z0-9_]*$"
    )

    VERSION_PATTERN = re.compile(
        r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$"
    )

    def load(self, directory: Path) -> MCMSPlugin:
        """Load and validate a plugin from its root directory."""

        directory = Path(directory).resolve(strict=True)

        if not directory.is_dir():
            raise PluginManifestError(
                "Plugin source must be a directory."
            )

        manifest_path = directory / self.MANIFEST_FILENAME

        self._validate_regular_file(manifest_path)

        if manifest_path.stat().st_size > MAX_MANIFEST_SIZE:
            raise PluginManifestError(
                "Plugin manifest exceeds the maximum allowed size."
            )

        try:
            with manifest_path.open("rb") as manifest_file:
                raw_manifest = manifest_file.read(
                    MAX_MANIFEST_SIZE + 1
                )

            if len(raw_manifest) > MAX_MANIFEST_SIZE:
                raise PluginManifestError(
                    "Plugin manifest exceeds the maximum allowed size."
                )

            data = json.loads(
                raw_manifest.decode("utf-8"),
                object_pairs_hook=self._reject_duplicate_keys,
            )

        except PluginManifestError:
            raise

        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise PluginManifestError(
                f"Cannot read plugin manifest: {exc}"
            ) from exc

        if not isinstance(data, dict):
            raise PluginManifestError(
                "Plugin manifest must be a JSON object."
            )

        self._validate_schema(data)
        self._validate_metadata(data)
        self._validate_dependencies(data)
        self._validate_resources(directory, data)

        return MCMSPlugin(
            **{
                field: data[field]
                for field in self.REQUIRED_FIELDS
            },
            **{
                field: data.get(field, [])
                for field in self.RESOURCE_DIRECTORIES
            },
            dependencies=data.get("dependencies", []),
        )

    @staticmethod
    def _reject_duplicate_keys(
        pairs: list[tuple[str, Any]],
    ) -> dict[str, Any]:
        """Reject duplicate keys in JSON objects."""

        result = {}

        for key, value in pairs:
            if key in result:
                raise PluginManifestError(
                    f"Duplicate manifest key: {key}"
                )

            result[key] = value

        return result

    def _validate_schema(self, data: dict[str, Any]) -> None:
        """Validate the manifest's top-level structure."""

        unexpected = set(data) - self.ALLOWED_FIELDS
        missing = self.REQUIRED_FIELDS - set(data)

        if unexpected:
            raise PluginManifestError(
                f"Unexpected manifest fields: {sorted(unexpected)}"
            )

        if missing:
            raise PluginManifestError(
                f"Missing required fields: {sorted(missing)}"
            )

    def _validate_metadata(self, data: dict[str, Any]) -> None:
        """Validate required metadata fields."""

        for field, maximum_length in self.METADATA_LIMITS.items():
            value = data[field]

            if not isinstance(value, str):
                raise PluginManifestError(
                    f"'{field}' must be a string."
                )

            if not value.strip():
                raise PluginManifestError(
                    f"'{field}' cannot be empty."
                )

            if value != value.strip():
                raise PluginManifestError(
                    f"'{field}' cannot contain surrounding whitespace."
                )

            if len(value) > maximum_length:
                raise PluginManifestError(
                    f"'{field}' exceeds {maximum_length} characters."
                )

        if not self.IDENTIFIER_PATTERN.fullmatch(data["identifier"]):
            raise PluginManifestError(
                "Invalid plugin identifier."
            )

        if not self.VERSION_PATTERN.fullmatch(data["version"]):
            raise PluginManifestError(
                "Version must use MAJOR.MINOR.PATCH format."
            )

    def _validate_dependencies(
        self,
        data: dict[str, Any],
    ) -> None:
        """Validate plugin dependency identifiers."""

        dependencies = data.get("dependencies", [])

        if not isinstance(dependencies, list):
            raise PluginManifestError(
                "'dependencies' must be a list."
            )

        seen: set[str] = set()

        for dependency in dependencies:
            if not isinstance(dependency, str):
                raise PluginManifestError(
                    "Dependency identifiers must be strings."
                )

            if len(dependency) > MAX_IDENTIFIER_LENGTH:
                raise PluginManifestError(
                    "Dependency identifier is too long."
                )

            if not self.IDENTIFIER_PATTERN.fullmatch(dependency):
                raise PluginManifestError(
                    f"Invalid dependency identifier: {dependency}"
                )

            if dependency == data["identifier"]:
                raise PluginManifestError(
                    "A plugin cannot depend on itself."
                )

            if dependency in seen:
                raise PluginManifestError(
                    f"Duplicate dependency: {dependency}"
                )

            seen.add(dependency)

    def _validate_resources(
        self,
        directory: Path,
        data: dict[str, Any],
    ) -> None:
        """Validate declared resource paths and their files."""

        for field, resource_directory in (
            self.RESOURCE_DIRECTORIES.items()
        ):
            filenames = data.get(field, [])

            if not isinstance(filenames, list):
                raise PluginManifestError(
                    f"'{field}' must be a list."
                )

            seen: set[str] = set()
            resource_root = directory / resource_directory

            for filename in filenames:
                if not isinstance(filename, str):
                    raise PluginManifestError(
                        f"Invalid filename in '{field}'."
                    )

                if (
                    not filename
                    or len(filename) > MAX_RESOURCE_PATH_LENGTH
                    or "\\" in filename
                ):
                    raise PluginManifestError(
                        f"Invalid resource path: {filename!r}"
                    )

                path = PurePosixPath(filename)

                if (
                    path.is_absolute()
                    or any(
                        part in ("", ".", "..")
                        for part in filename.split("/")
                    )
                ):
                    raise PluginManifestError(
                        f"Unsafe resource path: {filename}"
                    )

                if filename in seen:
                    raise PluginManifestError(
                        f"Duplicate resource: {filename}"
                    )

                seen.add(filename)

                target = resource_root.joinpath(*path.parts)

                self._validate_resource_file(
                    directory,
                    resource_root,
                    target,
                )

    def _validate_resource_file(
        self,
        plugin_root: Path,
        resource_root: Path,
        target: Path,
    ) -> None:
        """Ensure a resource is a regular file inside its resource root."""

        if not resource_root.exists():
            raise PluginManifestError(
                f"Missing resource directory: {resource_root}"
            )

        self._validate_regular_file(
            resource_root,
            allow_directory=True,
        )

        current = resource_root

        if not resource_root.is_relative_to(plugin_root):
            raise PluginManifestError(
                "Resource directory escapes plugin root."
            )

        # Inspect every directory component without following symlinks.
        try:
            for part in target.relative_to(resource_root).parts[:-1]:
                current = current / part

                self._validate_regular_file(
                    current,
                    allow_directory=True,
                )

            self._validate_regular_file(target)

        except FileNotFoundError as exc:
            raise PluginManifestError(
                f"Missing resource: {target}"
            ) from exc

    @staticmethod
    def _validate_regular_file(
        path: Path,
        allow_directory: bool = False,
    ) -> None:
        """Reject symlinks and non-regular filesystem entries."""

        import stat

        try:
            mode = path.lstat().st_mode
        except OSError:
            raise

        if stat.S_ISLNK(mode):
            raise PluginManifestError(
                f"Symbolic links are not allowed: {path}"
            )

        if allow_directory and stat.S_ISDIR(mode):
            return

        if not stat.S_ISREG(mode):
            raise PluginManifestError(
                f"Expected a regular file: {path}"
            )