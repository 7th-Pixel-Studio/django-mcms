# mcms_render/serialization/serializer.py

from collections.abc import Mapping
from typing import Any
from uuid import UUID, uuid4
from types import FunctionType
import json
from pathlib import Path

from mcms_render.node import RenderNode
from mcms_render.tree import RenderTree
from mcms_design import Style

from mcms_data import DataContext, DataContextType

from mcms_render.exceptions import InvalidRenderTreeDataError


class RenderTreeSerializer:
    """
    Serialize and deserialize RenderTree instances.

    The serializer operates on Python dictionaries. JSON encoding and
    decoding should be handled separately by the caller.
    """

    VERSION = 1
    _INDENT = 2

    def serialize(
        self,
        tree: RenderTree,
    ) -> dict[str, Any]:
        """
        Serialize a RenderTree into a Python dictionary.
        """
        return {
            "version": self.VERSION,
            "tree": self._serialize_node(tree.root, tree.get_children, tree.root.data_context != None),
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

    def to_file(
        self,
        tree: RenderNode,
        path: Path
    ) -> str:
        data = self.serialize(tree)

        with path.open("w") as file:
            json.dump(data, file)

        return str(path)
        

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

    def from_file(
            self,
            path: Path
        ) -> RenderTree:

            try:
                with path.open("r") as file:
                    data = json.load(file)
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
        has_context: bool = False
    ) -> dict[str, Any]:
        """
        Serialize a single RenderNode recursively.
        """
        if not has_context:
            has_context = node.data_context != None

        node_values = dict(node.values)
        if has_context and "id" in node_values:
            del node_values["id"]

        return {
            "id": str(node.id) if not has_context else None,
            "component_id": node.component_id,
            "values": node_values,
            "style": self._serialize_style(node.style),
            "data_context": self._serialize_data_context(node.data_context),
            "children": [
                self._serialize_node(child, get_children, has_context)
                for child in get_children(node.id)
            ],
        }

    def _serialize_data_context(
        self,
        data_context: DataContext,
    ) ->  dict[str, str]:
        """
        Serialize a single DataContext
        """
        if not data_context:
            return {}
        
        return {
            "type": data_context.type.value if data_context.type else None,
            "context": data_context.context,
            "source": data_context.source,
            "query": dict(data_context.query) if not data_context.query is None else None
        }

    def _serialize_style(
        self,
        style: Style | None
    ):
        if not style:
            return {}

        style_dict = {}
        if style.properties:
            style_dict["properties"] = dict(style.properties)
        if style.states:
            state_dict = {}
            for state, state_style in style.states.items():
                state_dict[state] = self._serialize_style(state_style)
            style_dict["states"] = state_dict
        if style.effects:
            style_dict["effects"] = list(style.effects)
        if style.extends:
            style_dict["extends"] = str(style.extends)
        return style_dict

    def _deserialize_tree(
        self,
        data: Mapping[str, Any],
    ) -> RenderTree:
        """
        Construct a RenderTree from serialized root node data.
        """

        root = self._deserialize_node(data)

        tree = RenderTree(root=root)

        self._restore_children(
            tree=tree,
            parent=root,
            data=data,
            has_context=root.data_context != None
        )

        tree.validate()

        return tree

    def _deserialize_node(
        self,
        data: Mapping[str, Any],
        has_context: bool = False
    ) -> RenderNode:
        """
        Deserialize a RenderNode recursively.
        """
        data_context = self._get_mapping(
            data,
            "data_context",
            nullable=True
        )

        node_id = self._deserialize_uuid(data, has_context= has_context if has_context else data_context != {})

        component_id = self._get_required_string(
            data,
            "component_id",
        )

        values = self._get_mapping(
            data,
            "values",
            nullable=True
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

        return RenderNode(
            id=node_id,
            component_id=component_id,
            values=dict(values),
            style=self._deserialize_style(style),
            data_context=self._deserialize_data_context(data_context)
        )

    def _deserialize_data_context(
        self,
        ctx_dict: Mapping[str, Any]
    ) -> DataContext:
        if ctx_dict == {}:
            return None
        
        res = DataContext(
            type=DataContextType(ctx_dict["type"]),
            source=ctx_dict["source"],
            context=ctx_dict["context"],
            query=dict(ctx_dict["query"])
        )
        return res

    def _deserialize_style(
        self,
        style_dict: Mapping[str, Any]
    ):
        style_dict = dict(style_dict)
        style_state = {}
        if "states"in style_dict:
            for key, value in dict(style_dict["states"]).items():
                style_state[key] = self._deserialize_style_properties(value)

        responsive_state = {}
        if "responsive" in style_dict:
            for key, value in dict(style_dict["responsive"]).items():
                responsive_state[key] = self._deserialize_style_properties(value)

        return Style(
            properties=self._deserialize_style_properties(style_dict),
            states=style_state,
            responsive=responsive_state,
            effects=tuple(style_state["effects"]) if "effects" in style_state else (),
            animations=tuple(style_state["animations"]) if "animations" in style_state else (),
            extends=str(style_state["extends"]) if "extends" in style_state else None
        )

    def _deserialize_style_properties(
        self,
        style_dict: Mapping[str, str]
    ):
        if style_dict:
            style_dict = dict(style_dict)
            if "properties" in style_dict:
                return dict(style_dict["properties"])

        return {}
        

    def _restore_children(
        self,
        tree: RenderTree,
        parent: RenderNode,
        data: Mapping[str, Any],
        has_context: bool = False
    ) -> None:
        """
        Restore the child relationships represented by serialized data.
        """

        children = data.get("children", [])

        if not isinstance(children, list):
            raise InvalidRenderTreeDataError(
                "RenderNode 'children' must be a list."
            )

        for child_data in children:
            if not isinstance(child_data, Mapping):
                raise InvalidRenderTreeDataError(
                    "Each RenderNode child must be a mapping."
                )

            child = self._deserialize_node(child_data, has_context=has_context)

            tree.add_child(
                parent.id,
                child,
            )

            self._restore_children(
                tree=tree,
                parent=child,
                data=child_data,
                has_context=child.data_context != None
            )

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
        has_context: bool = False
    ) -> UUID:
        value = data.get("id")

        if has_context and value is None:
            return uuid4()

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
        nullable: bool = False,
    ) -> Mapping[str, Any]:        
        value = data.get(name)

        if nullable and value is None:
            return {}

        if not isinstance(value, Mapping):
            raise InvalidRenderTreeDataError(
                f"RenderNode '{name}' must be a mapping."
            )

        return value