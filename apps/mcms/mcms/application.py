# mcms/application.py

from django.apps import apps

from mcms.runtime import MCMSRuntime


def create_runtime(
) -> MCMSRuntime:

    components_config = apps.get_app_config(
        "mcms_components",
    )

    data_config = apps.get_app_config(
        "mcms_data",
    )

    design_config = apps.get_app_config(
        "mcms_design"
    )

    plugins_config = apps.get_app_config(
        "mcms_plugins"
    )
    
    from mcms_pages.repository import PageRepository

    return MCMSRuntime(
        component_registry=(
            components_config.component_registry
        ),
        data_registry=(
            data_config.data_registry
        ),
        data_context_executor=(
            data_config.data_context_executor
        ),
        design_manager = design_config.manager,
        page_repository = PageRepository(),
        plugin_registry = plugins_config.plugin_registry,
        plugin_installer = plugins_config.plugin_installer
    )