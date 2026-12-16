"""
A generic, name-keyed registry: the base of every MCMS registry.

Registries hold the things MCMS looks up by name (components, fields, themes'
values, plugins, …). Registering a name twice, or asking for an unknown name,
raises an MCMS error rather than silently replacing or returning nothing.
"""

from __future__ import annotations

from collections.abc import ItemsView, Iterator, KeysView, ValuesView
from typing import Any, Protocol

from mcms.core.exceptions import (
    RegistryItemAlreadyRegisteredError,
    RegistryItemNotFoundError,
)


class Serializable(Protocol):
    """Anything with a ``serialize()`` method, as :meth:`Registry.serialize` needs."""

    def serialize(self) -> Any:
        """Return a JSON-compatible representation."""
        ...


class Registry[T]:
    """
    Generic registry mapping names to items of type ``T``.

    The registry behaves like a read-only mapping (``in``, ``[]``, ``len``,
    iteration over names) plus explicit methods to change it.
    """

    def __init__(self) -> None:
        self._items: dict[str, T] = {}

    def register(self, name: str, item: T) -> None:
        """
        Add ``item`` under ``name``.

        Raises
        ------
        RegistryItemAlreadyRegisteredError
            If ``name`` is already registered.
        """
        if name in self._items:
            raise RegistryItemAlreadyRegisteredError(f"'{name}' is already registered.")

        self._items[name] = item

    def get(self, name: str) -> T:
        """
        Return the item registered under ``name``.

        Raises
        ------
        RegistryItemNotFoundError
            If ``name`` is not registered.
        """
        try:
            return self._items[name]
        except KeyError as exc:
            raise RegistryItemNotFoundError(f"'{name}' is not registered.") from exc

    def unregister(self, name: str) -> T:
        """
        Remove and return the item registered under ``name``.

        Raises
        ------
        RegistryItemNotFoundError
            If ``name`` is not registered.
        """
        try:
            return self._items.pop(name)
        except KeyError as exc:
            raise RegistryItemNotFoundError(f"'{name}' is not registered.") from exc

    def clear(self) -> None:
        """Remove every item."""
        self._items.clear()

    def update(self, name: str, value: T) -> None:
        """
        Replace the item registered under ``name``.

        Raises
        ------
        RegistryItemNotFoundError
            If ``name`` is not registered.
        """
        if name not in self._items:
            raise RegistryItemNotFoundError(f"'{name}' is not registered.")
        self._items[name] = value

    def keys(self) -> KeysView[str]:
        """Return the registered names."""
        return self._items.keys()

    def values(self) -> ValuesView[T]:
        """Return the registered items."""
        return self._items.values()

    def items(self) -> ItemsView[str, T]:
        """Return ``(name, item)`` pairs."""
        return self._items.items()

    def __str__(self) -> str:
        return str(self._items)

    def __contains__(self, name: object) -> bool:
        return name in self._items

    def __getitem__(self, name: str) -> T:
        return self.get(name)

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self) -> Iterator[str]:
        return iter(self._items)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Registry):
            return NotImplemented
        return self._items == other._items

    __hash__ = None  # type: ignore[assignment]  # mutable, so not hashable

    def serialize[S: Serializable](self: Registry[S]) -> dict[str, Any]:
        """Return ``{name: item.serialize()}`` for registries of serializable items."""
        return {name: item.serialize() for name, item in self._items.items()}
