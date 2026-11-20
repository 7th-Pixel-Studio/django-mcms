from mcms_data.contexts.base import DataContext, DataContextType
import pytest

from uuid import UUID, uuid4

from mcms_render.node import RenderNode
from mcms_render.tree import RenderTree
from mcms_render.serialization import RenderTreeSerializer
from mcms_render.exceptions import InvalidRenderTreeDataError
from mcms_design import Style


ROOT_ID = UUID("00000000-0000-0000-0000-000000000001")
HEADING_ID = UUID("00000000-0000-0000-0000-000000000002")
TEXT_ID = UUID("00000000-0000-0000-0000-000000000003")
BUTTON_ID = UUID("00000000-0000-0000-0000-000000000004")


def create_root_node() -> RenderNode:
    return RenderNode(
        id=ROOT_ID,
        component_id="container",
        values={
            "id": str(ROOT_ID),
        },
        style=Style(
            properties={
                "display": "flex",
            }
        ),
    )


def create_test_tree() -> RenderTree:
    root = create_root_node()

    return RenderTree(
        root=root,
    )


def create_test_tree_with_children() -> RenderTree:
    root = create_root_node()

    heading = RenderNode(
        id=HEADING_ID,
        component_id="heading",
        values={
            "id": str(HEADING_ID),
            "content": "Hello World",
            "level": 1,
        },
        style=Style(
            properties={
                "font-size": "2rem",
            }
        ),
    )

    text = RenderNode(
        id=TEXT_ID,
        component_id="text",
        values={
            "id": str(TEXT_ID),
            "content": "Some descriptive text.",
        },
        style=Style(
            properties={
                "margin-top": "1rem",
            },
        ),
    )

    button = RenderNode(
        id=BUTTON_ID,
        component_id="button",
        values={
            "id": str(BUTTON_ID),
            "value": "Submit",
            "type": "submit",
        },
        style=Style(
            properties={
                "display": "inline-block",
            },
        ),
    )

    tree = RenderTree(
        root=root,
    )

    tree.add_child(root.id, heading)
    tree.add_child(root.id, text)
    tree.add_child(root.id, button)

    return tree


def test_serialize_empty_tree():
    tree = create_test_tree()

    serializer = RenderTreeSerializer()

    data = serializer.serialize(tree)

    assert data == {
        "version": 1,
        "tree": {
            "id": str(ROOT_ID),
            "component_id": "container",
            "values": {
                "id": str(ROOT_ID),
            },
            "style": {
                "properties": {
                    "display": "flex",
                }
            },
            "children": [],
            "data_context": {},
        },
    }


def test_serialize_includes_version():
    tree = create_test_tree()

    serializer = RenderTreeSerializer()

    data = serializer.serialize(tree)

    assert data["version"] == 1


def test_serialize_preserves_node_id():
    tree = create_test_tree()

    serializer = RenderTreeSerializer()

    data = serializer.serialize(tree)

    assert data["tree"]["id"] == str(ROOT_ID)


def test_serialize_preserves_component_id():
    tree = create_test_tree()

    serializer = RenderTreeSerializer()

    data = serializer.serialize(tree)

    assert data["tree"]["component_id"] == "container"


def test_serialize_preserves_values():
    tree = create_test_tree_with_children()

    serializer = RenderTreeSerializer()

    data = serializer.serialize(tree)

    assert data["tree"]["children"][0]["values"] == {
        "id": str(HEADING_ID),
        "content": "Hello World",
        "level": 1,
    }


def test_serialize_preserves_style():
    tree = create_test_tree_with_children()

    serializer = RenderTreeSerializer()

    data = serializer.serialize(tree)

    assert data["tree"]["style"] == {
        "properties": {
            "display": "flex",
        },
    }

    assert data["tree"]["children"][0]["style"] == {
        "properties": {
            "font-size": "2rem",
        }
    }


def test_serialize_preserves_child_order():
    tree = create_test_tree_with_children()

    serializer = RenderTreeSerializer()

    data = serializer.serialize(tree)

    children = data["tree"]["children"]

    assert [child["id"] for child in children] == [
        str(HEADING_ID),
        str(TEXT_ID),
        str(BUTTON_ID),
    ]


def test_serialize_preserves_nested_children():
    root = create_root_node()

    container = RenderNode(
        id=HEADING_ID,
        component_id="container",
        values={
            "id": str(HEADING_ID),
        },
    )

    heading = RenderNode(
        id=TEXT_ID,
        component_id="heading",
        values={
            "id": str(TEXT_ID),
            "content": "Nested heading",
        },
    )

    tree = RenderTree(
        root=root,
    )

    tree.add_child(root.id, container)
    tree.add_child(container.id, heading)

    serializer = RenderTreeSerializer()

    data = serializer.serialize(tree)

    nested_child = data["tree"]["children"][0]["children"][0]

    assert nested_child["id"] == str(TEXT_ID)
    assert nested_child["component_id"] == "heading"


def test_deserialize_empty_tree():
    serializer = RenderTreeSerializer()

    data = {
        "version": 1,
        "tree": {
            "id": str(ROOT_ID),
            "component_id": "container",
            "values": {
                "id": str(ROOT_ID),
            },
            "style": {
                "properties": {
                    "display": "flex",
                },
            },
            "children": [],
            "data_context": {},
        },
    }

    tree = serializer.deserialize(data)

    assert tree.root.id == ROOT_ID
    assert tree.root.component_id == "container"
    assert tree.root.values == {
        "id": str(ROOT_ID),
    }
    assert tree.root.style == Style(
        properties={
            "display": "flex",
        }
    )
    assert tree.get_children(tree.root.id) == []


def test_deserialize_preserves_node_id():
    serializer = RenderTreeSerializer()

    data = {
        "version": 1,
        "tree": {
            "id": str(ROOT_ID),
            "component_id": "container",
            "values": {
                "id": str(ROOT_ID),
            },
            "style": {},
            "children": [],
            "data_context": {},
        },
    }

    tree = serializer.deserialize(data)

    assert tree.root.id == ROOT_ID


def test_deserialize_preserves_component_id():
    serializer = RenderTreeSerializer()

    data = {
        "version": 1,
        "tree": {
            "id": str(ROOT_ID),
            "component_id": "container",
            "values": {
                "id": str(ROOT_ID),
            },
            "style": {},
            "children": [],
            "data_context": {},
        },
    }

    tree = serializer.deserialize(data)

    assert tree.root.component_id == "container"


def test_deserialize_preserves_values():
    serializer = RenderTreeSerializer()

    data = {
        "version": 1,
        "tree": {
            "id": str(ROOT_ID),
            "component_id": "heading",
            "values": {
                "id": str(ROOT_ID),
                "content": "Hello",
                "level": 2,
            },
            "style": {},
            "children": [],
            "data_context": {},
        },
    }

    tree = serializer.deserialize(data)

    assert tree.root.values == {
        "id": str(ROOT_ID),
        "content": "Hello",
        "level": 2,
    }


def test_deserialize_preserves_style():
    serializer = RenderTreeSerializer()

    data = {
        "version": 1,
        "tree": {
            "id": str(ROOT_ID),
            "component_id": "container",
            "values": {
                "id": str(ROOT_ID),
            },
            "style": {
                "properties": {
                    "display": "grid",
                    "gap": "1rem",
                },
            },
            "children": [],
            "data_context": {},
        },
    }

    tree = serializer.deserialize(data)

    assert tree.root.style == Style(
        properties={
            "display": "grid",
            "gap": "1rem",
        }
    )


def test_deserialize_preserves_child_order():
    serializer = RenderTreeSerializer()

    data = {
        "version": 1,
        "tree": {
            "id": str(ROOT_ID),
            "component_id": "container",
            "values": {
                "id": str(ROOT_ID),
            },
            "style": {},
            "children": [
                {
                    "id": str(HEADING_ID),
                    "component_id": "heading",
                    "values": {
                        "id": str(HEADING_ID),
                        "content": "Heading",
                    },
                    "style": {},
                    "children": [],
                    "data_context": {},
                },
                {
                    "id": str(TEXT_ID),
                    "component_id": "text",
                    "values": {
                        "id": str(TEXT_ID),
                        "content": "Text",
                    },
                    "style": {},
                    "children": [],
                    "data_context": {},
                },
                {
                    "id": str(BUTTON_ID),
                    "component_id": "button",
                    "values": {
                        "id": str(BUTTON_ID),
                        "value": "Submit",
                    },
                    "style": {},
                    "children": [],
                    "data_context": {},
                },
            ],
            "data_context": {},
        },
    }

    tree = serializer.deserialize(data)

    assert [node.id for node in tree.get_children(tree.root.id)] == [
        HEADING_ID,
        TEXT_ID,
        BUTTON_ID,
    ]


def test_deserialize_preserves_nested_children():
    serializer = RenderTreeSerializer()

    data = {
        "version": 1,
        "tree": {
            "id": str(ROOT_ID),
            "component_id": "container",
            "values": {
                "id": str(ROOT_ID),
            },
            "style": {},
            "children": [
                {
                    "id": str(HEADING_ID),
                    "component_id": "container",
                    "values": {
                        "id": str(HEADING_ID),
                    },
                    "style": {},
                    "children": [
                        {
                            "id": str(TEXT_ID),
                            "component_id": "heading",
                            "values": {
                                "id": str(TEXT_ID),
                                "content": "Nested heading",
                            },
                            "style": {},
                            "children": [],
                            "data_context": {},
                        },
                    ],
                    "data_context": {},
                },
            ],
            "data_context": {},
        },
    }

    tree = serializer.deserialize(data)

    container = tree.get_children(tree.root.id)[0]
    heading = tree.get_children(container.id)[0]

    assert container.id == HEADING_ID
    assert heading.id == TEXT_ID
    assert heading.component_id == "heading"


def test_deserialize_registers_all_nodes():
    tree = create_test_tree_with_children()

    serializer = RenderTreeSerializer()

    data = serializer.serialize(tree)
    restored = serializer.deserialize(data)

    assert {str(id) for id in restored.nodes} == {
        str(ROOT_ID),
        str(HEADING_ID),
        str(TEXT_ID),
        str(BUTTON_ID),
    }


def test_deserialize_preserves_parent_relationships():
    tree = create_test_tree_with_children()

    serializer = RenderTreeSerializer()

    data = serializer.serialize(tree)
    restored = serializer.deserialize(data)

    heading = restored.get_children(restored.root.id)[0]
    text = restored.get_children(restored.root.id)[1]
    button = restored.get_children(restored.root.id)[2]

    assert tree.get_parent(heading.id) == restored.root
    assert tree.get_parent(text.id) == restored.root
    assert tree.get_parent(button.id) == restored.root


def test_round_trip_preserves_tree():
    tree = create_test_tree_with_children()

    serializer = RenderTreeSerializer()

    data = serializer.serialize(tree)
    restored = serializer.deserialize(data)

    assert restored.root.id == tree.root.id
    assert restored.root.component_id == tree.root.component_id
    assert restored.root.values == tree.root.values
    assert restored.root.style == tree.root.style

    assert restored.children_mapping == tree.children_mapping


def test_round_trip_preserves_nested_tree():
    root = create_root_node()

    container = RenderNode(
        id=HEADING_ID,
        component_id="container",
        values={
            "id": str(HEADING_ID),
        },
        style=Style(
            properties={
                "display": "flex",
            },
        ),
    )

    heading = RenderNode(
        id=TEXT_ID,
        component_id="heading",
        values={
            "id": str(TEXT_ID),
            "content": "Hello",
        },
    )

    button = RenderNode(
        id=BUTTON_ID,
        component_id="button",
        values={
            "id": str(BUTTON_ID),
            "value": "Continue",
        },
    )

    tree = RenderTree(
        root=root,
    )

    tree.add_child(root.id, container)
    tree.add_child(container.id, heading)
    tree.add_child(container.id, button)

    serializer = RenderTreeSerializer()

    data = serializer.serialize(tree)
    restored = serializer.deserialize(data)

    restored_container = restored.get_children(restored.root.id)[0]
    assert restored_container.id == HEADING_ID
    assert tree.get_parent(restored_container.id) == restored.root

    assert [node.id for node in restored.get_children(restored_container.id)] == [
        TEXT_ID,
        BUTTON_ID,
    ]

    assert all(
        restored.get_parent(node.id) == restored_container
        for node in restored.get_children(restored_container.id)
    )


def test_round_trip_preserves_all_node_ids():
    tree = create_test_tree_with_children()

    serializer = RenderTreeSerializer()

    data = serializer.serialize(tree)
    restored = serializer.deserialize(data)

    original_ids = {id for id in tree.nodes}

    restored_ids = {id for id in restored.nodes}

    assert restored_ids == original_ids


def test_deserialize_creates_new_node_objects():
    tree = create_test_tree_with_children()

    serializer = RenderTreeSerializer()

    data = serializer.serialize(tree)
    restored = serializer.deserialize(data)

    assert restored is not tree
    assert restored.root is not tree.root

    for original, new in zip(
        tree.nodes,
        restored.nodes,
    ):
        assert new is not original


def test_deserialize_preserves_uuid_type():
    serializer = RenderTreeSerializer()

    data = {
        "version": 1,
        "tree": {
            "id": str(ROOT_ID),
            "component_id": "container",
            "values": {
                "id": str(ROOT_ID),
            },
            "style": {},
            "children": [],
            "data_context": {},
        },
    }

    tree = serializer.deserialize(data)

    assert isinstance(tree.root.id, UUID)


def test_deserialize_raises_for_missing_version():
    serializer = RenderTreeSerializer()

    with pytest.raises(InvalidRenderTreeDataError):
        serializer.deserialize(
            {
                "tree": {},
            }
        )


def test_deserialize_raises_for_non_integer_version():
    serializer = RenderTreeSerializer()

    with pytest.raises(InvalidRenderTreeDataError):
        serializer.deserialize(
            {
                "version": "1",
                "tree": {},
            }
        )


def test_deserialize_raises_for_unsupported_version():
    serializer = RenderTreeSerializer()

    with pytest.raises(InvalidRenderTreeDataError):
        serializer.deserialize(
            {
                "version": 999,
                "tree": {},
            }
        )


def test_deserialize_raises_when_tree_is_missing():
    serializer = RenderTreeSerializer()

    with pytest.raises(InvalidRenderTreeDataError):
        serializer.deserialize(
            {
                "version": 1,
            }
        )


def test_deserialize_raises_when_tree_is_not_mapping():
    serializer = RenderTreeSerializer()

    with pytest.raises(InvalidRenderTreeDataError):
        serializer.deserialize(
            {
                "version": 1,
                "tree": [],
            }
        )


def test_deserialize_raises_when_node_id_is_missing():
    serializer = RenderTreeSerializer()

    with pytest.raises(InvalidRenderTreeDataError):
        serializer.deserialize(
            {
                "version": 1,
                "tree": {
                    "component_id": "button",
                    "values": {},
                    "style": {},
                    "children": [],
                    "data_context": {},
                },
            }
        )


def test_deserialize_raises_when_node_id_is_not_string():
    serializer = RenderTreeSerializer()

    with pytest.raises(InvalidRenderTreeDataError):
        serializer.deserialize(
            {
                "version": 1,
                "tree": {
                    "id": 123,
                    "component_id": "button",
                    "values": {},
                    "style": {},
                    "children": [],
                    "data_context": {},
                },
            }
        )


def test_deserialize_raises_for_invalid_uuid():
    serializer = RenderTreeSerializer()

    with pytest.raises(InvalidRenderTreeDataError):
        serializer.deserialize(
            {
                "version": 1,
                "tree": {
                    "id": "not-a-uuid",
                    "component_id": "button",
                    "values": {},
                    "style": {},
                    "children": [],
                    "data_context": {},
                },
            }
        )


def test_deserialize_raises_when_component_id_is_missing():
    serializer = RenderTreeSerializer()

    with pytest.raises(InvalidRenderTreeDataError):
        serializer.deserialize(
            {
                "version": 1,
                "tree": {
                    "id": str(ROOT_ID),
                    "values": {},
                    "style": {},
                    "children": [],
                    "data_context": {},
                },
            }
        )


def test_deserialize_raises_when_component_id_is_not_string():
    serializer = RenderTreeSerializer()

    with pytest.raises(InvalidRenderTreeDataError):
        serializer.deserialize(
            {
                "version": 1,
                "tree": {
                    "id": str(ROOT_ID),
                    "component_id": 123,
                    "values": {},
                    "style": {},
                    "children": [],
                    "data_context": {},
                },
            }
        )


def test_deserialize_raises_when_values_are_missing():
    serializer = RenderTreeSerializer()

    with pytest.raises(InvalidRenderTreeDataError):
        serializer.deserialize({"version": 1})


def test_deserialize_raises_when_values_are_not_mapping():
    serializer = RenderTreeSerializer()

    with pytest.raises(InvalidRenderTreeDataError):
        serializer.deserialize(
            {
                "version": 1,
                "tree": {
                    "id": str(ROOT_ID),
                    "component_id": "button",
                    "values": [],
                    "style": {},
                    "children": [],
                    "data_context": {},
                },
            }
        )


def test_deserialize_raises_when_style_is_missing():
    serializer = RenderTreeSerializer()

    with pytest.raises(InvalidRenderTreeDataError):
        serializer.deserialize(
            {
                "version": 1,
                "tree": {
                    "id": str(ROOT_ID),
                    "component_id": "button",
                    "values": {},
                    "children": [],
                    "data_context": {},
                },
            }
        )


def test_deserialize_raises_when_style_is_not_mapping():
    serializer = RenderTreeSerializer()

    with pytest.raises(InvalidRenderTreeDataError):
        serializer.deserialize(
            {
                "version": 1,
                "tree": {
                    "id": str(ROOT_ID),
                    "component_id": "button",
                    "values": {},
                    "style": [],
                    "children": [],
                    "data_context": {},
                },
            }
        )


def test_deserialize_raises_when_children_are_not_list():
    serializer = RenderTreeSerializer()

    with pytest.raises(InvalidRenderTreeDataError):
        serializer.deserialize(
            {
                "version": 1,
                "tree": {
                    "id": str(ROOT_ID),
                    "component_id": "container",
                    "values": {},
                    "style": {},
                    "children": {},
                    "data_context": {},
                },
            }
        )


def test_deserialize_raises_when_child_is_not_mapping():
    serializer = RenderTreeSerializer()

    with pytest.raises(InvalidRenderTreeDataError):
        serializer.deserialize(
            {
                "version": 1,
                "tree": {
                    "id": str(ROOT_ID),
                    "component_id": "container",
                    "values": {},
                    "style": {},
                    "children": [
                        "invalid-child",
                    ],
                    "data_context": {},
                },
            }
        )


def test_deserialize_preserves_explicit_uuid():
    explicit_id = uuid4()

    serializer = RenderTreeSerializer()

    data = {
        "version": 1,
        "tree": {
            "id": str(explicit_id),
            "component_id": "button",
            "values": {
                "id": str(explicit_id),
            },
            "style": {},
            "children": [],
            "data_context": {},
        },
    }

    tree = serializer.deserialize(data)

    assert tree.root.id == explicit_id
    assert tree.root.values["id"] == str(explicit_id)


def test_to_json_returns_json_string():
    tree = create_test_tree()

    serializer = RenderTreeSerializer()

    result = serializer.to_json(tree)

    assert isinstance(result, str)


def test_from_json_reconstructs_tree():
    tree = create_test_tree_with_children()

    serializer = RenderTreeSerializer()

    value = serializer.to_json(tree)
    restored = serializer.from_json(value)

    assert restored.root.id == tree.root.id
    assert restored.root.component_id == tree.root.component_id
    assert restored.root.values == tree.root.values
    assert restored.root.style == tree.root.style


def test_json_round_trip_preserves_child_order():
    tree = create_test_tree_with_children()

    serializer = RenderTreeSerializer()

    value = serializer.to_json(tree)
    restored = serializer.from_json(value)

    assert [node.id for node in restored.get_children(restored.root.id)] == [
        node.id for node in tree.get_children(tree.root.id)
    ]


def test_from_json_raises_for_invalid_json():
    serializer = RenderTreeSerializer()

    with pytest.raises(InvalidRenderTreeDataError):
        serializer.from_json("{invalid json")


def test_from_json_raises_when_json_is_not_object():
    serializer = RenderTreeSerializer()

    with pytest.raises(InvalidRenderTreeDataError):
        serializer.from_json("[]")


def test_to_json_supports_json_formatting_options():
    tree = create_test_tree()

    serializer = RenderTreeSerializer()

    result = serializer.to_json(tree)

    assert "\n" in result


# Test Serialization of RenderTree with Data Context does not retain id
def test_serialize_with_data_context_retains_id():
    root = create_root_node()

    child_with_context = RenderNode(
        id=HEADING_ID,
        component_id="heading",
        values={
            "id": str(HEADING_ID),
            "content": "Hello World",
        },
        data_context=DataContext(
            type=DataContextType.INTERNAL,
            source="destinations",
            context="post",
        ),
        style=None,
    )

    tree = RenderTree(
        root=root,
    )

    tree.add_child(root.id, child_with_context)

    serializer = RenderTreeSerializer()

    data = serializer.serialize(tree)
    assert data["tree"]["children"][0]["id"] == str(HEADING_ID)
    assert "id" not in data["tree"]["children"][0]["values"]
