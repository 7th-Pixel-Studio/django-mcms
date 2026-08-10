# mcms_render/serialization/serializer.py

from collections.abc import Mapping
from typing import Any, List
from uuid import UUID
from types import FunctionType
import json

from mcms_render.node import RenderNode
from mcms_render.tree import RenderTree

from mcms_render.exceptions import InvalidRenderTreeDataError


class RenderTreeSerializer:
    """
    Serialize and deserialize RenderTree instances.

    The serializer operates on Python dictionaries. JSON encoding and
    decoding should be handled separately by the caller.
    """

    VERSION = 1
    _INDENT = 4

    def serialize(
        self,
        tree: RenderTree,
    ) -> dict[str, Any]:
        """
        Serialize a RenderTree into a Python dictionary.
        """
        return {
            "version": self.VERSION,
            "tree": self._serialize_node(tree.root, tree.get_children),
        }

    def deserialize(
        self,
        data: Mapping[str, Any],
    ) -> RenderTree:
        """
        Deserialize a RenderTree from a Python mapping.
        """
        version = self._get_version(data)

        if version != self.VERSION:
            raise InvalidRenderTreeDataError(
                f"Unsupported render tree serialization version: {version}."
            )

        tree_data = data.get("tree")

        if not isinstance(tree_data, Mapping):
            raise InvalidRenderTreeDataError(
                "Serialized render tree must contain a 'tree' mapping."
            )

        tree = self._deserialize_tree(tree_data)

        tree.validate()

        return tree

    def to_json(
        self,
        tree: RenderTree,
    ) -> str:
        """
        Serialize a RenderTree to a JSON string.
        """
        data = self.serialize(tree)

        return json.dumps(data, indent=self._INDENT)

    def from_json(
        self,
        value: str,
    ) -> RenderTree:
        """
        Deserialize a RenderTree from a JSON string.
        """
        try:
            data = json.loads(value)
        except json.JSONDecodeError as exc:
            raise InvalidRenderTreeDataError(
                "Invalid JSON render tree data."
            ) from exc

        if not isinstance(data, Mapping):
            raise InvalidRenderTreeDataError(
                "JSON render tree data must decode to an object."
            )

        return self.deserialize(data)

    def _serialize_node(
        self,
        node: RenderNode,
        get_children: FunctionType,
    ) -> dict[str, Any]:
        """
        Serialize a single RenderNode recursively.
        """
        return {
            "id": str(node.id),
            "component_id": node.component_id,
            "values": dict(node.values),
            "style": dict(node.style),
            "children": [
                self._serialize_node(child, get_children)
                for child in get_children(node.id)
            ],
        }

    def _deserialize_tree(
        self,
        data: Mapping[str, Any],
    ) -> RenderTree:
        """
        Construct a RenderTree from serialized root node data.
        """
        children_map: dict[UUID, RenderNode] = {}
        root = self._deserialize_node(data, children_map)

        id_list = list(children_map.keys())
        id_list.reverse()
        tree = RenderTree(root=root)

        if children_map:
            for id in id_list:
                children = children_map[id]
                for child in children:
                    tree.add_child(id, child=child)

        return tree

    def _deserialize_node(
        self,
        data: Mapping[str, Any],
        children_map: dict[UUID, RenderNode],
    ) -> RenderNode:
        """
        Deserialize a RenderNode recursively.
        """
        node_id = self._deserialize_uuid(data)

        component_id = self._get_required_string(
            data,
            "component_id",
        )

        values = self._get_mapping(
            data,
            "values",
        )

        style = self._get_mapping(
            data,
            "style",
        )

        children = data.get("children", [])

        if not isinstance(children, list):
            raise InvalidRenderTreeDataError(
                "RenderNode 'children' must be a list."
            )

        node = RenderNode(
            id=node_id,
            component_id=component_id,
            values=dict(values),
            style=dict(style),
        )

        for child_data in children:
            if not isinstance(child_data, Mapping):
                raise InvalidRenderTreeDataError(
                    "Each RenderNode child must be a mapping."
                )

            child = self._deserialize_node(child_data, children_map)
            self._append_deserialized_node_children(node_id, child, children_map)

        return node

    def _append_deserialized_node_children(self, parent_id: UUID, child: RenderNode, children_map: dict[UUID, List[RenderNode]],) -> None:
        if parent_id in children_map:
            children_map[parent_id].append(child)
        else:
            children_map[parent_id] = [child]

    @staticmethod
    def _get_version(
        data: Mapping[str, Any],
    ) -> int:
        version = data.get("version")

        if not isinstance(version, int):
            raise InvalidRenderTreeDataError(
                "Serialized render tree must contain an integer 'version'."
            )

        return version

    @staticmethod
    def _deserialize_uuid(
        data: Mapping[str, Any],
    ) -> UUID:
        value = data.get("id")

        if not isinstance(value, str):
            raise InvalidRenderTreeDataError(
                "RenderNode 'id' must be a UUID string."
            )

        try:
            return UUID(value)
        except ValueError as exc:
            raise InvalidRenderTreeDataError(
                f"Invalid RenderNode UUID: {value!r}."
            ) from exc

    @staticmethod
    def _get_required_string(
        data: Mapping[str, Any],
        name: str,
    ) -> str:
        value = data.get(name)

        if not isinstance(value, str):
            raise InvalidRenderTreeDataError(
                f"RenderNode '{name}' must be a string."
            )

        return value

    @staticmethod
    def _get_mapping(
        data: Mapping[str, Any],
        name: str,
    ) -> Mapping[str, Any]:
        value = data.get(name)

        if not isinstance(value, Mapping):
            raise InvalidRenderTreeDataError(
                f"RenderNode '{name}' must be a mapping."
            )

        return value