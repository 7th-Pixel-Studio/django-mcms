"""Shortcuts to the design app's manager and serializers."""

from __future__ import annotations

from typing import cast

from django.apps import apps

from mcms.design.apps import MCMSDesignConfig
from mcms.design.manager import DesignManager
from mcms.design.serialization.registry import ValueSerializationRegistry


def get_design_app() -> MCMSDesignConfig:
    """Return the design app's configuration."""
    return cast(MCMSDesignConfig, apps.get_app_config("mcms_design"))


def get_design_manager() -> DesignManager:
    """Return the design manager."""
    return get_design_app().manager


def get_serializer_registry() -> ValueSerializationRegistry:
    """Return the token value serializers."""
    return get_design_app().serializers
