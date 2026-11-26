"""
Tests for the MCMS ComponentRegistry.
"""

from mcms_components.registry import ComponentRegistry
from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata


def create_component(
    identifier: str,
) -> Component:
    """
    Create a minimal component with the supplied identifier.
    """
    return Component(
        metadata=ComponentMetadata(
            identifier=identifier,
            label=identifier.capitalize(),
        ),
    )


def test_registry_starts_empty():
    """
    A newly created registry should contain no components.
    """
    registry = ComponentRegistry()

    assert len(registry) == 0


def test_registry_registers_component():
    """
    Registered components should be retrievable by name.
    """
    registry = ComponentRegistry()
    component = create_component("button")

    registry.register_component(component)

    assert registry.get("button") is component


def test_registry_contains_component():
    """
    The registry should support membership checks.
    """
    registry = ComponentRegistry()
    component = create_component("button")

    registry.register_component(component)

    assert "button" in registry
    assert "image" not in registry


def test_registry_unregisters_component():
    """
    Components should be removable from the registry.
    """
    registry = ComponentRegistry()
    component = create_component("button")

    registry.register_component(component)
    registry.unregister_component("button")

    assert "button" not in registry
    assert len(registry) == 0
