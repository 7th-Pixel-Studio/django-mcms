"""
Core fixes from M1b.

* Every check id that ``mcms.core.checks`` reports exists. Three were missing,
  so an invalid, empty or deprecated setting crashed the system checks instead
  of being reported.
* ``Registry.unregister`` returns the removed item, as its body always did.
"""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

from mcms.core import checks
from mcms.core.constants import CheckIDs
from mcms.core.exceptions import RegistryItemNotFoundError
from mcms.core.registry import Registry


def _ids_used_by_checks() -> set[str]:
    """Return every ``CheckIDs.<NAME>`` referenced in mcms/core/checks.py."""
    tree = ast.parse(Path(checks.__file__).read_text(encoding="utf-8"))
    return {
        node.attr
        for node in ast.walk(tree)
        if isinstance(node, ast.Attribute)
        and isinstance(node.value, ast.Name)
        and node.value.id == "CheckIDs"
    }


def test_every_check_id_used_is_defined() -> None:
    used = _ids_used_by_checks()

    assert used, "expected checks.py to reference CheckIDs"
    assert all(hasattr(CheckIDs, name) for name in used)


def test_check_ids_are_unique_and_namespaced() -> None:
    values = [
        value
        for name, value in vars(CheckIDs).items()
        if name.isupper() and isinstance(value, str)
    ]

    assert len(values) == len(set(values))
    assert all(value.startswith(("mcms.E", "mcms.W")) for value in values)


class _Item:
    def __init__(self, name: str) -> None:
        self.name = name

    def serialize(self) -> dict[str, str]:
        return {"name": self.name}


def test_unregister_returns_the_removed_item() -> None:
    registry: Registry[_Item] = Registry()
    item = _Item("a")
    registry.register("a", item)

    assert registry.unregister("a") is item
    assert "a" not in registry


def test_unregister_of_an_unknown_name_raises() -> None:
    with pytest.raises(RegistryItemNotFoundError):
        Registry[_Item]().unregister("missing")


def test_serialize_uses_each_items_serialize() -> None:
    registry: Registry[_Item] = Registry()
    registry.register("a", _Item("a"))

    assert registry.serialize() == {"a": {"name": "a"}}


def test_registries_compare_by_content_and_are_not_hashable() -> None:
    first: Registry[str] = Registry()
    second: Registry[str] = Registry()
    first.register("x", "1")
    second.register("x", "1")

    assert first == second
    with pytest.raises(TypeError):
        hash(first)
