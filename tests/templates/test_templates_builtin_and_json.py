"""
Templates (M7a): every built-in template can be added in the editor, and
template JSON (as plugins ship it) is read strictly.
"""

from __future__ import annotations

import json

import pytest

from mcms.components.builtin import register_builtin_components
from mcms.components.registry import ComponentRegistry
from mcms.layouts.layout import MCMSLayout
from mcms.render.node import RenderNode
from mcms.render.serialization import RenderTreeSerializer
from mcms.render.tree import RenderTree
from mcms.templates.builtin import register_builtin_templates
from mcms.templates.definition import TemplateDefinition
from mcms.templates.enums import TemplateKind
from mcms.templates.exceptions import TemplateValidationError
from mcms.templates.registry import TemplateRegistry
from mcms.templates.serialization import TemplateSerializer


def _builtin() -> TemplateRegistry:
    registry = TemplateRegistry()
    register_builtin_templates(registry)
    return registry


def test_every_builtin_template_is_valid_for_the_builtin_components() -> None:
    """The editor validates added nodes, so a template must be valid to be added."""
    components = ComponentRegistry()
    register_builtin_components(components)

    for identifier, template in _builtin().items():
        tree = template.instantiate()
        for node_id in tree.parent_mapping:
            try:
                tree.validate_values(components, [node_id])
            except Exception as error:  # pragma: no cover - the message is the point
                node = tree.get_node(node_id)
                pytest.fail(f"{identifier}: {node.component_id}: {error}")


def test_page_navigation_buttons_carry_their_direction() -> None:
    template = _builtin().get("page-navigation")
    directions = [
        node.values.get("data-direction")
        for node in template.tree.nodes.values()
        if node.component_id == "navigation_button"
    ]
    assert directions == ["previous", "next"] or sorted(directions) == [
        "next",
        "previous",
    ]


def _template() -> TemplateDefinition:
    tree = RenderTree(root=RenderNode("container"))
    tree.add_child(tree.root_id, RenderNode("paragraph", {"content": "Hi"}))
    return TemplateDefinition(
        identifier="card", name="Card", kind=TemplateKind.COMPONENT, tree=tree
    )


def test_json_round_trip_and_an_object_tree() -> None:
    serializer = TemplateSerializer()
    original = _template()

    again = serializer.from_json(serializer.to_json(original))
    assert again.identifier == "card"
    assert again.tree == original.tree

    payload = json.loads(serializer.to_json(original))
    payload["tree"] = RenderTreeSerializer().serialize(original.tree)
    assert serializer.from_json(json.dumps(payload)).tree == original.tree


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"identifier": 5}, "'identifier' must be a string"),
        ({"kind": "widget"}, "'kind' must be one of"),
        ({"description": []}, "'description' must be a string"),
        ({"tree": None}, "has no 'tree'"),
        ({"tree": "{not json"}, "tree is invalid"),
    ],
)
def test_invalid_template_json_is_explained(
    change: dict[str, object], message: str
) -> None:
    payload = json.loads(TemplateSerializer().to_json(_template()))
    payload.update(change)

    with pytest.raises(TemplateValidationError, match=message):
        TemplateSerializer().from_json(json.dumps(payload))


def test_not_json_and_not_an_object() -> None:
    with pytest.raises(TemplateValidationError, match="not valid JSON"):
        TemplateSerializer().from_json("{")
    with pytest.raises(TemplateValidationError, match="JSON object"):
        TemplateSerializer().from_json("[]")


def test_the_layout_content_template_is_a_content_node() -> None:
    template = _builtin().get("layout-content")

    assert template.kind is TemplateKind.LAYOUT
    assert MCMSLayout.get_content_node(template.tree) == str(template.tree.root_id)
