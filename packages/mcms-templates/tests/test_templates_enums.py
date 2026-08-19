"""
Unit tests for TemplateDefinition.
"""

import pytest

from mcms_templates import TemplateDefinition, TemplateKind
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

    tree = RenderTree(
        root=root_node
    )

    tree.add_child(root_node.id, heading_node)
    return tree



def test_template_definition_stores_template_metadata() -> None:
    """Verify that template metadata is stored correctly."""
    render_tree = generate_render_tree()
    template = TemplateDefinition(
        identifier="hero",
        name="Hero",
        kind=TemplateKind.SECTION,
        tree=render_tree,
        description="A reusable hero section.",
    )

    assert template.identifier == "hero"
    assert template.name == "Hero"
    assert template.kind is TemplateKind.SECTION
    assert template.tree is render_tree
    assert template.description == "A reusable hero section."


def test_template_definition_description_defaults_to_empty_string() -> None:
    """Verify the default template description."""
    render_tree = generate_render_tree()
    template = TemplateDefinition(
        identifier="hero",
        name="Hero",
        kind=TemplateKind.SECTION,
        tree=render_tree,
    )

    assert template.description == ""


def test_template_definition_is_immutable() -> None:
    """Verify that template metadata cannot be reassigned."""
    render_tree = generate_render_tree()
    template = TemplateDefinition(
        identifier="hero",
        name="Hero",
        kind=TemplateKind.SECTION,
        tree=render_tree,
    )

    with pytest.raises(AttributeError):
        template.name = "Changed"