"""
Component registry for django-mcms.

The registry provides discovery of reusable component definitions.

It does not perform rendering, persistence or runtime editing.
"""

from mcms.components.component import Component
from mcms.core.registry import Registry


class ComponentRegistry(Registry[Component]):
    """
    Registry containing reusable MCMS components.

    Components are identified by their metadata name.

    Example
    -------

    >>> registry.register(button)
    >>> registry.get("button")
    Component(...)
    """

    def __init__(self) -> None:
        """
        Initialize an empty component registry.
        """
        self._items: dict[str, Component] = {}

    def register_component(
        self,
        component: Component,
    ) -> None:
        """
        Register a component.

        Parameters
        ----------
        component:
            Component to register.

        Raises
        ------
        ComponentAlreadyRegisteredError
            If another component already uses the same name.
        """
        super().register(component.metadata.identifier, component)

    def unregister_component(
        self,
        name: str,
    ) -> None:
        """
        Remove a component from the registry.

        Parameters
        ----------
        name:
            Name of the component to remove.

        Raises
        ------
        ComponentNotFoundError
            If the component is not registered.
        """
        super().unregister(name)
