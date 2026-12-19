"""A design manager with the built-in serializers, without Django apps (M4a tests)."""

from __future__ import annotations

from mcms.design.builtin import register_builtin_serializers
from mcms.design.manager import DesignManager
from mcms.design.serialization.exporter import JSONExporter
from mcms.design.serialization.importer import JSONImporter
from mcms.design.serialization.registry import ValueSerializationRegistry


def design_manager() -> DesignManager:
    """Return a manager like the design app's, built directly."""
    registry = ValueSerializationRegistry()
    register_builtin_serializers(registry)
    return DesignManager(
        importer=JSONImporter(registry), exporter=JSONExporter(registry)
    )
