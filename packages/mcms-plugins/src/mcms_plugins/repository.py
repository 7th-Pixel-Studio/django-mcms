from mcms_plugins.models.plugin import PluginModel
from mcms_plugins.mapping import plugin_model_to_domain
from mcms_plugins.plugin import MCMSPlugin

class PluginRepository:
    def get(
        self,
    ) -> list[tuple[MCMSPlugin, bool]]:
        plugin_models = PluginModel.objects.all()

        result_set = []
        for plugin_model in plugin_models:
            result_set.append(plugin_model_to_domain(plugin_model))

        return result_set

    def activate(
        self,
        identifier: str
    ) -> MCMSPlugin:
        PluginModel.objects.filter(identifier=identifier).update(
            active=True
        )

        plugin_model = PluginModel.objects.get(identifier=identifier)
        plugin, active = plugin_model_to_domain(plugin_model)

        return plugin

    def deactivate(
        self,
        identifier: str
    ) -> str:
        PluginModel.objects.filter(identifier=identifier).update(
            active=False
        )       

        return identifier

    def install(
        self,
        plugin: MCMSPlugin
    ) -> tuple[MCMSPlugin, bool]:
        plugin_model = PluginModel.objects.create(
            identifier=plugin.identifier,
            name=plugin.name,
            version=plugin.version,
            author=plugin.author,
            description=plugin.description
        )

        return plugin, False

    def uninstall(
        self,
        identifier: str
    ):
        PluginModel.objects.filter(
            identifier=identifier
        ).delete()