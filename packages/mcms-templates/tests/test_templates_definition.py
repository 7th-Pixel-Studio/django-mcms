"""
Unit tests for MCMS template enumerations.
"""

from mcms_templates import TemplateKind, TemplateDefinition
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


def test_template_kind_contains_expected_values() -> None:
    """Verify that all supported template kinds are defined."""
    assert TemplateKind.COMPONENT.value == "component"
    assert TemplateKind.SECTION.value == "section"
    assert TemplateKind.PAGE.value == "page"


def test_template_kind_is_a_string_enum() -> None:
    """Verify that TemplateKind members behave as strings."""
    assert isinstance(TemplateKind.COMPONENT, str)
    assert TemplateKind.COMPONENT == "component"

def test_template_definition_instantiates_render_tree() -> None:
    """
    Verify that template instantiation creates an independent
    RenderTree from the template tree.
    """
    render_tree = generate_render_tree()

    template = TemplateDefinition(
        identifier="hero",
        name="Hero",
        kind=TemplateKind.SECTION,
        tree=render_tree,
    )

    instance = template.instantiate()

    assert isinstance(instance, RenderTree)
    assert instance is not template.tree

def test_template_instantiation_generates_new_node_identifiers() -> None:
    """
    Verify that instantiating a template creates new identifiers for
    the cloned RenderNodes.
    """
    render_tree = generate_render_tree()

    template = TemplateDefinition(
        identifier="hero",
        name="Hero",
        kind=TemplateKind.SECTION,
        tree=render_tree,
    )

    instance = template.instantiate()

    assert str(instance.root.id) != str(template.tree.root.id)
    assert str(instance.root.values["id"]) == str(instance.root.id)

def test_template_instantiation_generates_new_identifiers_recursively() -> None:
    """
    Verify that all nodes in an instantiated template receive new
    identifiers while preserving the tree structure.
    """
    render_tree = generate_render_tree()

    template = TemplateDefinition(
        identifier="hero",
        name="Hero",
        kind=TemplateKind.SECTION,
        tree=render_tree,
    )

    instance = template.instantiate()

    original_nodes = template.tree.nodes
    instance_nodes = instance.nodes

    assert len(instance_nodes) == len(original_nodes)

    original_ids = {node for node in original_nodes.keys()}
    instance_ids = {node for node in instance_nodes.keys()}

    assert original_ids.isdisjoint(instance_ids)

def test_template_instantiation_creates_independent_tree() -> None:
    """
    Verify that modifying an instantiated tree does not modify the
    template's original RenderTree.
    """
    render_tree = generate_render_tree()

    template = TemplateDefinition(
        identifier="hero",
        name="Hero",
        kind=TemplateKind.SECTION,
        tree=render_tree,
    )

    instance = template.instantiate()

    original_root_id = template.tree.root.id

    instance.root.values["id"] = "changed"

    assert template.tree.root.id == original_root_id
    assert instance.root.values["id"] != template.tree.root.values["id"]