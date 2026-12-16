from django.db import transaction

from mcms.plugins.mapping import plugin_model_to_domain
from mcms.plugins.models.plugin import PluginModel
from mcms.plugins.plugin import MCMSPlugin


class PluginRepository:
    def get(
        self,
    ) -> list[tuple[MCMSPlugin, bool]]:
        plugin_models = PluginModel.objects.all()

        result_set = []
        for plugin_model in plugin_models:
            result_set.append(plugin_model_to_domain(plugin_model))

        return result_set

    @transaction.atomic
    def activate(self, identifier: str) -> MCMSPlugin:
        PluginModel.objects.filter(identifier=identifier).update(active=True)

        plugin_model = PluginModel.objects.get(identifier=identifier)
        plugin, active = plugin_model_to_domain(plugin_model)

        return plugin

    @transaction.atomic
    def deactivate(self, identifier: str) -> str:
        PluginModel.objects.filter(identifier=identifier).update(active=False)

        return identifier

    @transaction.atomic
    def install(self, plugin: MCMSPlugin) -> tuple[MCMSPlugin, bool]:
        PluginModel.objects.create(
            identifier=plugin.identifier,
            name=plugin.name,
            version=plugin.version,
            author=plugin.author,
            description=plugin.description,
        )

        return plugin, False

    @transaction.atomic
    def uninstall(self, identifier: str):
        PluginModel.objects.filter(identifier=identifier).delete()
