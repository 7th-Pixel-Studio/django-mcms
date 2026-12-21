"""The plugin hook fields every component has (M13b)."""

from __future__ import annotations

from unittest.mock import Mock
from uuid import UUID

import pytest

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.components.registry import ComponentRegistry
from mcms.content.exceptions import FieldValidationError
from mcms.render.node import RenderNode
from mcms.render.renderer import Renderer, RenderMode
from mcms.render.tree import RenderTree

ROOT = UUID(int=1)


def _time() -> Component:
    return Component(
        metadata=ComponentMetadata(identifier="time", label="Time"),
        html_tag="time",
    )


def _render(values: dict[str, object]) -> str:
    component = _time()
    registry = ComponentRegistry()
    registry.register("time", component)
    tree = RenderTree(root=RenderNode("time", values, id=ROOT))
    return Renderer(registry, Mock()).render(tree, mode=RenderMode.STRICT)


def test_every_component_has_the_hook_fields() -> None:
    fields = _time().fields

    assert fields["plugin"].default is None
    assert fields["plugin_options"].default is None


def test_the_hooks_become_data_attributes() -> None:
    html = _render({"plugin": "countdown", "plugin_options": "end=2027-01-01"})

    assert 'data-mcms-plugin="countdown"' in html
    assert 'data-mcms-plugin-options="end=2027-01-01"' in html


def test_elements_without_hooks_get_no_attribute() -> None:
    assert "data-mcms-plugin" not in _render({})


def test_hook_values_are_escaped() -> None:
    html = _render({"plugin": "countdown", "plugin_options": 'expired=<b>"x"</b>'})

    assert 'data-mcms-plugin-options="expired=&lt;b&gt;&quot;x&quot;&lt;/b&gt;"' in html


def test_long_options_are_refused() -> None:
    field = _time().fields["plugin_options"]

    with pytest.raises(FieldValidationError):
        field.validate("x" * 1001)
