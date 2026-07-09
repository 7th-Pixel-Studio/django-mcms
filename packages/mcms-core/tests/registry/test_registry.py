
import pytest

from mcms_core.exceptions import  ( 
    RegistryItemAlreadyRegisteredError,
    RegistryItemNotFoundError
)

from mcms_core.registry import Registry


def test_register_item() -> None:
    registry = Registry[int]()

    registry.register("one", 1)

    assert registry["one"] == 1

def test_duplicate_registration_raises() -> None:
    registry = Registry[int]()

    registry.register("one", 1)

    with pytest.raises(
        RegistryItemAlreadyRegisteredError
    ):
        registry.register("one", 2)

def test_unregister() -> None:
    registry = Registry[int]()

    registry.register("one", 1)
    registry.unregister("one")

    assert "one" not in registry

def test_get_unknown_item() -> None:
    registry = Registry[int]()

    with pytest.raises(
        RegistryItemNotFoundError
    ):
        registry.get("missing")

def test_clear_registry() -> None:
    registry = Registry[int]()

    registry.register("a", 1)
    registry.register("b", 2)

    registry.clear()

    assert len(registry) == 0