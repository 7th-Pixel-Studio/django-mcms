"""
Converting RenderTrees to and from dictionaries and JSON.

The format is versioned (``{"version": 1, "tree": {...}}``); each node holds
``id``, ``component_id``, ``values``, ``style``, ``data_context`` and
``children``. Invalid data raises
:class:`~mcms.render.exceptions.InvalidRenderTreeDataError` naming the bad part.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

from mcms.data.contexts.base import DataContext, DataContextType
from mcms.design.styles.style import Style
from mcms.render.exceptions import InvalidRenderTreeDataError
from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree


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
            "tree": self._serialize_node(
                tree.root, tree.get_children, tree.root.data_context is not None
            ),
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

    def to_file(self, tree: RenderTree, path: Path) -> str:
        """Write the tree to ``path`` as JSON and return the path."""
        data = self.serialize(tree)

        with path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=self._INDENT)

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
            raise InvalidRenderTreeDataError("Invalid JSON render tree data.") from exc

        if not isinstance(data, Mapping):
            raise InvalidRenderTreeDataError(
                "JSON render tree data must decode to an object."
            )

        return self.deserialize(data)

    def from_file(self, path: Path) -> RenderTree:
        """Read a tree from a JSON file."""
        try:
            with path.open("r", encoding="utf-8") as file:
                data = json.load(file)
        except json.JSONDecodeError as exc:
            raise InvalidRenderTreeDataError("Invalid JSON render tree data.") from exc

        if not isinstance(data, Mapping):
            raise InvalidRenderTreeDataError(
                "JSON render tree data must decode to an object."
            )

        return self.deserialize(data)

    def serialize_style(self, style: Style | None) -> dict[str, Any]:
        """Serialize a node style (the format the editor sends and receives)."""
        return self._serialize_style(style)

    def deserialize_style(self, data: Mapping[str, Any]) -> Style | None:
        """
        Rebuild a node style; ``None`` when ``data`` describes an empty style.

        Raises
        ------
        InvalidRenderTreeDataError
            If ``data`` has the wrong shape.
        """
        style = self._deserialize_style(data)
        return None if style.is_empty else style

    def deserialize_data_context(
        self, data: Mapping[str, Any] | None
    ) -> DataContext | None:
        """
        Rebuild a node data context; ``None`` for ``None`` or ``{}``.

        Raises
        ------
        InvalidRenderTreeDataError
            If ``data`` has the wrong shape or an unknown type.
        """
        if data is None:
            return None
        if not isinstance(data, Mapping):
            raise InvalidRenderTreeDataError("A data context must be a mapping.")
        return self._deserialize_data_context(data)

    def _serialize_node(
        self,
        node: RenderNode,
        get_children: Callable[[UUID], list[RenderNode]],
        has_context: bool = False,
    ) -> dict[str, Any]:
        """
        Serialize a single RenderNode and its descendants.

        Below a node with a data context, node ids are left out: such nodes are
        repeated once per data item, and get fresh ids when loaded.
        """
        if not has_context:
            has_context = node.data_context is not None

        node_values = dict(node.values)
        if has_context and "id" in node_values:
            del node_values["id"]

        return {
            "id": str(node.id),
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
        data_context: DataContext | None,
    ) -> dict[str, Any]:
        """Serialize a DataContext; ``{}`` when there is none."""
        if not data_context:
            return {}

        return {
            "type": data_context.type.value if data_context.type else None,
            "context": data_context.context,
            "source": data_context.source,
            "query": dict(data_context.query)
            if data_context.query is not None
            else None,
        }

    def _serialize_style(self, style: Style | None) -> dict[str, Any]:
        """
        Serialize a Style, recursively, leaving out empty parts.

        ``states`` and ``responsive`` hold nested styles in the same format.
        """
        if not style:
            return {}

        style_dict: dict[str, Any] = {}
        if style.properties:
            style_dict["properties"] = dict(style.properties)
        if style.states:
            style_dict["states"] = {
                state: self._serialize_style(state_style)
                for state, state_style in style.states.items()
            }
        if style.responsive:
            style_dict["responsive"] = {
                breakpoint: self._serialize_style(breakpoint_style)
                for breakpoint, breakpoint_style in style.responsive.items()
            }
        if style.effects:
            style_dict["effects"] = list(style.effects)
        if style.animations:
            style_dict["animations"] = list(style.animations)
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
            tree=tree, parent=root, data=data, has_context=root.data_context is not None
        )

        tree.validate()

        return tree

    def _deserialize_node(
        self, data: Mapping[str, Any], has_context: bool = False
    ) -> RenderNode:
        """
        Deserialize a RenderNode recursively.
        """

        # The helpers below raise InvalidRenderTreeDataError with a message naming
        # the bad field; let it propagate so callers (and the editor) see why the
        # data was rejected. A node that is not a mapping at all is rejected here.
        if not isinstance(data, Mapping):
            raise InvalidRenderTreeDataError("RenderNode data must be a mapping.")

        data_context = self._get_mapping(data, "data_context", nullable=True)

        component_id = self._get_required_string(
            data,
            "component_id",
        )

        node_id = self._deserialize_uuid(
            data, has_context=has_context if has_context else data_context != {}
        )

        values = self._get_mapping(data, "values", nullable=True)

        style = self._get_mapping(
            data,
            "style",
        )

        children = data.get("children", [])

        if not isinstance(children, list):
            raise InvalidRenderTreeDataError("RenderNode 'children' must be a list.")

        return RenderNode(
            id=node_id,
            component_id=component_id,
            values=dict(values),
            style=self._deserialize_style(style),
            data_context=self._deserialize_data_context(data_context),
        )

    def _deserialize_data_context(
        self, ctx_dict: Mapping[str, Any]
    ) -> DataContext | None:
        """Rebuild a DataContext; ``None`` for ``{}``."""
        if not ctx_dict:
            return None

        try:
            query = ctx_dict.get("query")
            return DataContext(
                type=DataContextType(ctx_dict["type"]),
                source=ctx_dict["source"],
                context=ctx_dict["context"],
                query=dict(query) if query is not None else None,
            )
        except (KeyError, TypeError, ValueError) as exc:
            raise InvalidRenderTreeDataError(
                f"Invalid RenderNode 'data_context': {exc}."
            ) from exc

    def _deserialize_style(self, style_dict: Mapping[str, Any]) -> Style:
        """
        Rebuild a Style from :meth:`_serialize_style` output, recursively.

        Raises
        ------
        InvalidRenderTreeDataError
            If a part has the wrong shape.
        """
        if not isinstance(style_dict, Mapping):
            raise InvalidRenderTreeDataError("A style must be a mapping.")

        properties = style_dict.get("properties") or {}
        states = style_dict.get("states") or {}
        responsive = style_dict.get("responsive") or {}
        for name, part in (
            ("properties", properties),
            ("states", states),
            ("responsive", responsive),
        ):
            if not isinstance(part, Mapping):
                raise InvalidRenderTreeDataError(f"Style '{name}' must be a mapping.")

        extends = style_dict.get("extends")
        return Style(
            properties={str(key): str(value) for key, value in properties.items()},
            states={
                str(key): self._deserialize_style(value)
                for key, value in states.items()
            },
            responsive={
                str(key): self._deserialize_style(value)
                for key, value in responsive.items()
            },
            effects=tuple(str(item) for item in style_dict.get("effects") or ()),
            animations=tuple(str(item) for item in style_dict.get("animations") or ()),
            extends=str(extends) if extends else None,
        )

    def _restore_children(
        self,
        tree: RenderTree,
        parent: RenderNode,
        data: Mapping[str, Any],
        has_context: bool = False,
    ) -> None:
        """
        Restore the child relationships represented by serialized data.
        """

        children = data.get("children", [])

        if not isinstance(children, list):
            raise InvalidRenderTreeDataError("RenderNode 'children' must be a list.")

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
                has_context=child.data_context is not None,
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
    def _deserialize_uuid(data: Mapping[str, Any], has_context: bool = False) -> UUID:
        value = data.get("id")

        if has_context and value is None:
            return uuid4()

        if not isinstance(value, str):
            raise InvalidRenderTreeDataError("RenderNode 'id' must be a UUID string.")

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
            raise InvalidRenderTreeDataError(f"RenderNode '{name}' must be a string.")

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
            raise InvalidRenderTreeDataError(f"RenderNode '{name}' must be a mapping.")

        return value
