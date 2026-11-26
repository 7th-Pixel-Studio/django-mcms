"""
Unit tests for the MCMS template registry.
"""

import pytest

from mcms_templates import (
    TemplateDefinition,
    TemplateKind,
    TemplateRegistry,
    TemplateValidationError,
)

from mcms_render import RenderTree, RenderNode


def generate_render_tree():
    heading_node = RenderNode(
        component_id="heading",
        values={
            "level": 1,
            "content": "Welcome to MCMS",
        },
    )

    root_node = RenderNode(
        component_id="container",
    )

    tree = RenderTree(root=root_node)

    tree.add_child(root_node.id, heading_node)
    return tree


def test_template_registry_registers_template() -> None:
    """Verify that a valid template can be registered."""
    render_tree = generate_render_tree()
    registry = TemplateRegistry()

    template = TemplateDefinition(
        identifier="hero",
        name="Hero",
        kind=TemplateKind.SECTION,
        tree=render_tree,
    )

    registry.register_template(template)

    assert registry.get("hero") is template


def test_template_registry_rejects_invalid_template() -> None:
    """Verify that invalid templates cannot enter the registry."""
    render_tree = generate_render_tree()
    registry = TemplateRegistry()

    template = TemplateDefinition(
        identifier="",
        name="Hero",
        kind=TemplateKind.SECTION,
        tree=render_tree,
    )

    with pytest.raises(TemplateValidationError):
        registry.register_template(template)
