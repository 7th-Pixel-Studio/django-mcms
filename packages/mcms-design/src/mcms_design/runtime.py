from django.apps import apps

from mcms_design.apps import MCMSDesignConfig


def get_design_app() -> MCMSDesignConfig:
    return apps.get_app_config(
        "mcms_design",
    )


def get_design_manager():
    return get_design_app().manager


def get_serializer_registry():
    return get_design_app().serializers
