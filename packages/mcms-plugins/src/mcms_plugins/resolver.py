"""Resolve and initialize MCMS plugin assets."""

import shutil
import stat
from pathlib import Path, PurePosixPath

from mcms_plugins.plugin import MCMSPlugin
from mcms_plugins.registry import PluginRegistry
from mcms_plugins.exceptions import PluginAssetResolverError


class PluginAssetResolver:
    """Resolve and initialize resources belonging to active plugins."""

    RESOURCE_DIRECTORIES = {
        "templates": "templates",
        "js": "js",
        "css": "css",
        "editor_js": "editor/js",
        "editor_css": "editor/css",
    }

    APPLICATION_RESOURCES = ("js", "css")
    EDITOR_RESOURCES = ("editor_js", "editor_css")

    def __init__(self, plugins_root: Path, static_root: Path, editor_static_root: Path) -> None:
        """Initialize the resolver with the global plugins directory."""

        self.plugins_root = Path(plugins_root).resolve()

        if not self.plugins_root.is_dir():
            raise PluginAssetResolverError(
                f"Plugin directory does not exist: {self.plugins_root}"
            )

        self.static_root = static_root
        self.editor_static_root = editor_static_root

    def resolve_plugin(
        self,
        plugin: MCMSPlugin,
        resource_type: str,
        relative: bool = False,
        relative_to: Path | None = None,
        editor: bool = False
    ) -> dict[str, list[Path]]:
        """Resolve all resources declared by a plugin."""

        resources: dict[str, list[Path]] = {}

        filenames = getattr(plugin, resource_type)

        resources[resource_type] = [
            self.resolve_file(
                plugin=plugin,
                resource_type=resource_type,
                filename=filename,
                relative=relative,
                relative_to=relative_to,
                editor=editor
            )
            for filename in filenames
        ]

        return resources

    def resolve_file(
        self,
        plugin: MCMSPlugin,
        resource_type: str,
        filename: str,
        relative: bool = False,
        relative_to: Path | None = None,
        editor: bool = False
    ) -> Path:
        """Resolve one declared plugin resource to its absolute path."""

        if resource_type not in self.RESOURCE_DIRECTORIES:
            raise PluginAssetResolverError(
                f"Unsupported resource type: {resource_type}"
            )

        declared_files = getattr(plugin, resource_type)

        if filename not in declared_files:
            raise PluginAssetResolverError(
                f"Undeclared resource '{filename}' in "
                f"plugin '{plugin.identifier}'."
            )

        relative_path = PurePosixPath(filename)

        if (
            not filename
            or "\\" in filename
            or "\x00" in filename
            or relative_path.is_absolute()
            or any(part in ("", ".", "..") for part in filename.split("/"))
        ):
            raise PluginAssetResolverError(
                f"Invalid plugin resource path: {filename}"
            )

        plugin_directory = (
            self.editor_static_root / plugin.identifier / plugin.version if editor else 
            self.static_root / plugin.identifier / plugin.version
        )

        resource_directory = self.RESOURCE_DIRECTORIES[resource_type]

        asset_path = plugin_directory / resource_directory / Path(*relative_path.parts)

        self._validate_path(
            plugin_directory,
            asset_path,
        )

        if relative:

            if relative_to:
                self._validate_path(relative_to, asset_path)
                asset_path = Path((str(asset_path).removeprefix(str(relative_to))))
            else:
                asset_path = Path((str(asset_path).split("static")[1]))

        return asset_path

    @staticmethod
    def _validate_path(root: Path, path: Path) -> None:
        """Validate a resource path without following symbolic links."""

        current = root

        for index, part in enumerate(path.relative_to(root).parts):
            current = current / part

            try:
                entry = current.lstat()
            except OSError as exc:
                raise PluginAssetResolverError(
                    f"Cannot inspect filesystem entry: {current}"
                ) from exc

            if stat.S_ISLNK(entry.st_mode):
                raise PluginAssetResolverError(
                    f"Symbolic links are not allowed: {current}"
                )

            is_last = index == len(path.relative_to(root).parts) - 1

            if is_last and not stat.S_ISREG(entry.st_mode):
                raise PluginAssetResolverError(
                    f"Expected a regular file: {current}"
                )

            if not is_last and not stat.S_ISDIR(entry.st_mode):
                raise PluginAssetResolverError(
                    f"Expected a directory: {current}"
                )

    def _copy_resources(
        self,
        plugin: MCMSPlugin,
        resource_types: tuple[str, ...],
        destination: Path,
    ) -> None:
        """Copy selected plugin resources into a static directory."""

        plugin_source = (
            self.plugins_root
            / plugin.identifier
            / plugin.version
        )

        for resource_type in resource_types:
            source_directory = (
                plugin_source / self.RESOURCE_DIRECTORIES[resource_type]
            )

            filenames = getattr(plugin, resource_type)

            for filename in filenames:
                relative_path = PurePosixPath(filename)

                source = source_directory.joinpath(*relative_path.parts)

                self._validate_path(plugin_source, source)

                target = (
                    destination
                    / plugin.identifier
                    / plugin.version
                    / self.RESOURCE_DIRECTORIES[resource_type]
                )

                target_file = target.joinpath(*relative_path.parts)

                target_file.parent.mkdir(
                    parents=True,
                    exist_ok=True,
                )

                if not target_file.exists():
                    shutil.copy2(source, target_file)


    def initiate_plugins(
        self,
        plugin_registry: PluginRegistry
    ) -> None:
        """Initialize static assets for all active plugins."""

        for name, plugin in plugin_registry.items():
            self.initiate_plugin(plugin)
            

    def initiate_plugin(
        self,
        plugin: MCMSPlugin
    ):
        self._copy_resources(
            plugin,
            self.APPLICATION_RESOURCES,
            Path(self.static_root),
        )

        self._copy_resources(
            plugin,
            self.EDITOR_RESOURCES,
            Path(self.editor_static_root),
        )