from pathlib import Path

from django.core.files.uploadedfile import UploadedFile
from django.templatetags.static import static

from mcms.plugins.exceptions import PluginAssetResolverError
from mcms.plugins.installer import PluginInstaller
from mcms.plugins.manifest import PluginManifestLoader
from mcms.plugins.plugin import MCMSPlugin
from mcms.plugins.registry import PluginRegistry
from mcms.plugins.repository import PluginRepository
from mcms.plugins.resolver import PluginAssetResolver


class PluginManager:
    temporary_file_dir = Path(__file__).parent / "static/temp"

    def __init__(
        self, plugin_registry: PluginRegistry, plugin_installer: PluginInstaller
    ) -> None:
        self.plugin_registry = plugin_registry
        self.plugin_installer = plugin_installer
        self.root_plugin_dir = plugin_installer.root
        self.plugin_repository = PluginRepository()

    def init_resolver(self, static_root: Path, editor_static_root: Path) -> None:
        self.plugin_installer.set_static_roots(static_root, editor_static_root)
        self.plugin_resolver = PluginAssetResolver(
            self.root_plugin_dir, static_root, editor_static_root
        )

    def init_default_plugins(self) -> None:
        """
        Copy the assets of every registered plugin into the static roots.

        Raises
        ------
        PluginAssetResolverError
            If init_resolver() has not been called first. Any error while
            copying is raised as-is, so the real cause is not hidden.
        """
        resolver = getattr(self, "plugin_resolver", None)
        if resolver is None:
            raise PluginAssetResolverError(
                "The plugin resolver is not initialised; "
                "call init_resolver() before init_default_plugins()."
            )
        resolver.initiate_plugins(self.plugin_registry)

    def activate(self, identifier: str) -> None:
        plugin: MCMSPlugin = self.plugin_repository.activate(identifier)
        if plugin.identifier not in self.plugin_registry:
            self.plugin_registry.register(plugin)
            self.plugin_resolver.initiate_plugin(plugin)

    def deactivate(self, identifier: str) -> None:
        self.plugin_repository.deactivate(identifier)
        if identifier in self.plugin_registry:
            self.plugin_registry.unregister(identifier)

    def install(self, source: Path) -> MCMSPlugin:
        plugin: MCMSPlugin = self.plugin_installer.install(source)
        return plugin

    def install_upload(self, uploadedFile: UploadedFile):
        tempFile = (self.temporary_file_dir / uploadedFile.name).resolve()

        tempFile.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        with tempFile.open("wb") as destination:
            destination.write(uploadedFile.file.read())
        plugin = self.install(tempFile)
        tempFile.unlink()
        return plugin

    def uninstall(self, identifier: str) -> None:
        self.plugin_repository.uninstall(identifier)
        if identifier in self.plugin_registry:
            self.plugin_registry.unregister(identifier)
        self.plugin_installer.uninstall(identifier)

    def load_js_file_list(
        self,
        is_editor: bool,
        is_static: bool,
        is_relative: bool = True,
        relative_to: Path | None = None,
    ) -> list[str]:
        file_list = []

        for key, plugin in self.plugin_registry.items():
            for file in self.plugin_resolver.resolve_plugin(
                plugin,
                "editor_js" if is_editor else "js",
                relative=is_relative,
                relative_to=relative_to,
                editor=is_editor,
            )["editor_js" if is_editor else "js"]:
                file_list.append(static(str(file)) if is_static else str(file))

        return file_list

    @property
    def manifest_loader(self) -> PluginManifestLoader:
        return self.plugin_installer.manifest_loader
