"""
Unit tests for MCMS template serialization.
"""

from mcms_templates import (
    TemplateDefinition,
    TemplateKind,
    TemplateSerializer,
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

    tree = RenderTree(
        root=root_node
    )

    tree.add_child(root_node.id, heading_node)
    return tree

def test_template_serializer_serializes_template() -> None:
    """Verify that a template can be serialized to JSON."""
    render_tree = generate_render_tree()
    template = TemplateDefinition(
        identifier="hero",
        name="Hero",
        kind=TemplateKind.SECTION,
        tree=render_tree,
        description="A reusable hero section.",
    )
    template_serializer = TemplateSerializer()

    serialized = template_serializer.to_json(template)

    assert isinstance(serialized, str)
    assert "hero" in serialized
    assert "Hero" in serialized
    assert "section" in serialized


def test_template_serializer_round_trips_template() -> None:
    """
    Verify that serialization followed by deserialization preserves
    the template definition.
    """
    render_tree = generate_render_tree()
    template = TemplateDefinition(
        identifier="hero",
        name="Hero",
        kind=TemplateKind.SECTION,
        tree=render_tree,
        description="A reusable hero section.",
    )
    template_serializer = TemplateSerializer()

    serialized = template_serializer.to_json(template)
    restored = template_serializer.from_json(serialized)

    assert restored.identifier == template.identifier
    assert restored.name == template.name
    assert restored.kind is template.kind
    assert restored.description == template.description
    assert restored.tree == template.tree