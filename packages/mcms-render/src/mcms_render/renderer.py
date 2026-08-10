"""
HTML renderer for django-mcms.

This module defines the renderer responsible for recursively converting
RenderTrees into HTML.
"""

from collections.abc import Mapping
from html import escape
from typing import Any

from mcms_components.component import Component
from mcms_core.registry import Registry

from mcms_render.node import RenderNode
from mcms_render.tree import RenderTree


class Renderer:
    """
    Render RenderTrees into HTML.

    The renderer resolves Component definitions through the
    ComponentRegistry and recursively renders RenderNodes.

    Components define the semantics of their values through:

    * ``html_tag``
    * ``attribute_fields``
    * ``content_field``

    The renderer interprets those definitions but does not contain
    component-specific rendering logic.
    """

    VOID_ELEMENTS = frozenset(
        {
            "area",
            "base",
            "br",
            "col",
            "embed",
            "hr",
            "img",
            "input",
            "link",
            "meta",
            "param",
            "source",
            "track",
            "wbr",
        }
    )

    def __init__(
        self,
        component_registry: Registry,
    ) -> None:
        self.component_registry = component_registry

    def render(
        self,
        tree: RenderTree,
    ) -> str:
        """
        Render an entire RenderTree into HTML.

        The tree is validated before rendering.
        """
        tree.validate(self.component_registry)

        return self.render_node(tree.root, tree)

    def render_node(
        self,
        node: RenderNode,
        tree: RenderTree
    ) -> str:
        """
        Render a RenderNode and all of its descendants.
        """
        component = self._resolve_component(node)

        tag = component.resolve_html_tag(
            dict(node.values),
        )

        if tag is None:
            content = self._render_content(component, node, tree)
            return content + self._render_children(node, tree)

        attributes = self._render_attributes(
            component,
            node.values,
        )

        content = self._render_content(
            component,
            node,
            tree
        )

        if tag.lower() in self.VOID_ELEMENTS:
            return f"<{tag}{attributes}>"

        return (
            f"<{tag}{attributes}>"
            f"{content}"
            f"</{tag}>"
        )

    def _resolve_component(
        self,
        node: RenderNode,
    ) -> Component:
        return self.component_registry.get(
            node.component_id,
        )

    def _render_attributes(
        self,
        component: Component,
        values: Mapping[str, Any],
    ) -> str:
        rendered_attributes: list[str] = []

        for attribute_name, field_name in (
            component.attribute_fields.items()
        ):
            if field_name not in values:
                continue

            value = values[field_name]

            rendered = self._render_attribute(
                attribute_name,
                value,
            )

            if rendered:
                rendered_attributes.append(rendered)

        if not rendered_attributes:
            return ""

        return " " + " ".join(
            rendered_attributes,
        )

    def _render_attribute(
        self,
        name: str,
        value: Any,
    ) -> str:
        if value is None:
            return ""

        if isinstance(value, bool):
            if not value:
                return ""

            return name

        return (
            f'{name}="{escape(str(value), quote=True)}"'
        )

    def _render_content(
        self,
        component: Component,
        node: RenderNode,
        tree: RenderTree
    ) -> str:
        if component.content_field is not None:
            value = node.values.get(
                component.content_field,
            )

            if value is not None:
                return escape(
                    str(value),
                )

        return self._render_children(node, tree)

    def _render_children(
        self,
        node: RenderNode,
        tree: RenderTree
    ) -> str:
        return "".join(
            self.render_node(child, tree)
            for child in tree.get_children(node.id)
        )