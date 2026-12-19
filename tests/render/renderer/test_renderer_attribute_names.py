"""
An attribute may take its value from a field of another name (review item C46).

``attribute_fields`` maps an HTML attribute to the field holding its value,
such as ``{"accept-charset": "accept_charset"}``. The value is stored under
the field's name. Before, the renderer looked the field up by the attribute's
name (a ``KeyError`` that dropped the whole element) and validation looked for
the value under the attribute's name.
"""

from __future__ import annotations

from decimal import Decimal
from unittest.mock import Mock

import pytest

from mcms.components.component import Component
from mcms.components.exceptions import ComponentValidationError
from mcms.components.metadata import ComponentMetadata
from mcms.components.registry import ComponentRegistry
from mcms.content.exceptions import FieldValidationError
from mcms.content.fields.numeric.decimal import DecimalField
from mcms.content.fields.string.text import TextField
from mcms.render.node import RenderNode
from mcms.render.renderer import Renderer
from mcms.render.tree import RenderTree

PRICE = Component(
    metadata=ComponentMetadata(identifier="price", label="Price"),
    html_tag="data",
    fields={
        "amount": DecimalField(name="amount", required=True, minimum=0, default=0),
        "label": TextField(name="label", required=True, default="0"),
    },
    attribute_fields={"value": "amount"},
    content_field="label",
)


def _render(values: dict[str, object]) -> str:
    registry = ComponentRegistry()
    registry.register_component(PRICE)
    node = RenderNode("price", values)
    tree = RenderTree(root=node)
    return Renderer(registry, Mock()).render_node(tree.root, tree, None, None)


def test_the_attribute_gets_the_value_of_its_field() -> None:
    html = _render({"amount": Decimal("12.50"), "label": "£12.50"})

    assert 'value="12.50"' in html
    assert "£12.50</data>" in html


def test_the_field_behind_an_attribute_is_validated() -> None:
    with pytest.raises((ComponentValidationError, FieldValidationError)):
        PRICE.validate_values({"amount": Decimal("-1"), "label": "x"})


def test_a_missing_required_field_behind_an_attribute_is_reported() -> None:
    with pytest.raises(ComponentValidationError, match="amount"):
        PRICE.validate_values({"label": "x"})


def test_the_built_in_form_renders_its_accept_charset() -> None:
    from mcms.components.components.form.form import FORM

    registry = ComponentRegistry()
    registry.register_component(FORM)
    node = RenderNode("form", {"accept_charset": "UTF-8"})
    tree = RenderTree(root=node)

    html = Renderer(registry, Mock()).render_node(tree.root, tree, None, None)

    assert 'accept-charset="UTF-8"' in html
