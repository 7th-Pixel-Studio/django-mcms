"""Component variants and "do not translate" (M4b)."""

from __future__ import annotations

from unittest.mock import Mock
from uuid import UUID

import pytest

from mcms.components.component import Component
from mcms.components.exceptions import ComponentValidationError
from mcms.components.metadata import ComponentMetadata
from mcms.components.registry import ComponentRegistry
from mcms.content.exceptions import FieldValidationError
from mcms.render.node import RenderNode
from mcms.render.renderer import Renderer, RenderMode
from mcms.render.tree import RenderTree

ROOT = UUID(int=1)


def _button(*variants: str) -> Component:
    return Component(
        metadata=ComponentMetadata(
            identifier="button", label="Button", variants=variants
        ),
        html_tag="button",
    )


def _render(component: Component, values: dict[str, object]) -> str:
    registry = ComponentRegistry()
    registry.register(component.metadata.identifier, component)
    tree = RenderTree(root=RenderNode(component.metadata.identifier, values, id=ROOT))
    return Renderer(registry, Mock()).render(tree, mode=RenderMode.STRICT)


def test_components_with_variants_get_a_variant_choice() -> None:
    field = _button("secondary", "ghost").fields["variant"]

    assert field.values == ("", "secondary", "ghost")  # type: ignore[attr-defined]


def test_components_without_variants_have_no_variant_field() -> None:
    assert "variant" not in _button().fields


def test_every_component_has_no_translate() -> None:
    assert "no_translate" in _button().fields


def test_the_variant_becomes_a_class() -> None:
    html = _render(_button("secondary"), {"variant": "secondary"})

    assert 'class="button button--secondary"' in html


def test_the_default_variant_adds_no_class() -> None:
    assert 'class="button"' in _render(_button("secondary"), {"variant": ""})


def test_unknown_variants_are_refused() -> None:
    with pytest.raises((ComponentValidationError, FieldValidationError)):
        _button("secondary").validate_values({"variant": "huge"})


def test_no_translate_renders_translate_no() -> None:
    assert 'translate="no"' in _render(_button(), {"no_translate": True})
    assert "translate=" not in _render(_button(), {"no_translate": False})


def test_builtin_components_declare_variants() -> None:
    from mcms.components.components.form.button import BUTTON
    from mcms.components.components.popup.alert import ALERT

    assert BUTTON.metadata.variants == ("secondary", "ghost", "danger")
    assert "danger" in ALERT.metadata.variants
    assert BUTTON.metadata.serialize()["variants"] == ["secondary", "ghost", "danger"]
