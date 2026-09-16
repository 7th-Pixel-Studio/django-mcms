from __future__ import annotations

from typing import Generic, Iterator, TypeVar

from mcms_core.exceptions import (
    RegistryItemAlreadyRegisteredError,
    RegistryItemNotFoundError,
)

T = TypeVar("T")


class Registry(Generic[T]):
    """
    Generic registry for django-mcms.
    """

    def __init__(self) -> None:
        self._items: dict[str, T] = {}

    def register(self, name: str, item: T) -> None:
        if name in self._items:
            raise RegistryItemAlreadyRegisteredError(
                f"'{name}' is already registered."
            )

        self._items[name] = item

    def get(self, name: str) -> T:
        try:
            return self._items[name]
        except KeyError as exc:
            raise RegistryItemNotFoundError(
                f"'{name}' is not registered."
            ) from exc
        
    def unregister(self, name: str) -> None:
        try:
            deleted_item = self._items[name]
            del self._items[name]
            return deleted_item
        except KeyError as exc:
            raise RegistryItemNotFoundError(
                f"'{name}' is not registered."
            ) from exc

    def clear(self) -> None:
        self._items.clear()

    def update(self, name: str, value: T):
        if not name in self._items.keys():
            raise RegistryItemNotFoundError(
                f"'{name}' is not registered."
            )
        self._items[name] = value

    def keys(self):
        return self._items.keys()


    def values(self):
        return self._items.values()


    def items(self):
        return self._items.items()

    def __str__(self):
        return str(self._items)

    def __contains__(self, name: object) -> bool:
        return name in self._items


    def __getitem__(self, name: str) -> T:
        return self.get(name)


    def __len__(self) -> int:
        return len(self._items)


    def __iter__(self) -> Iterator[str]:
        return iter(self._items)

    def __eq__(
        self,
        other: Registry,
    ) -> bool:
        if not isinstance(
            other,
            Registry,
        ):
            return NotImplemented

        return self._items == other._items

    def serialize(self) -> dict[str, str]:
        """
        Serialize the registry to a dictionary.
        """
        return {name: item.serialize() for name, item in self._items.items()}