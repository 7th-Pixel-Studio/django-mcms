"""
HTML renderer for django-mcms.

This module defines the renderer responsible for recursively converting
RenderTrees into HTML.
"""

from collections.abc import Mapping
from html import escape
from typing import Any

from django.http import HttpRequest

from mcms_components.component import Component
from mcms_core.registry import Registry

from mcms_render.node import RenderNode
from mcms_render.tree import RenderTree
from mcms_design import Style, DesignContext
from mcms_data import (
    RuntimeDataContext,
    DataContextExecutor,
    DataValueResolver
)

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
    data_value_resolver: DataValueResolver = DataValueResolver()

    def __init__(
        self,
        component_registry: Registry,
        data_context_executor: DataContextExecutor
    ) -> None:
        self.component_registry = component_registry
        self.data_context_executor = data_context_executor

    def render(
        self,
        tree: RenderTree,
        design_context: DesignContext | None = None,
        request: HttpRequest | None = None
    ) -> str:
        """
        Render an entire RenderTree into HTML.

        The tree is validated before rendering.
        """
        tree.validate(self.component_registry)

        data_context = None

        if request:
            data_context = RuntimeDataContext()
            data_context.request = request

        return self.render_node(tree.root, tree, design_context, data_context)

    def render_node(
        self,
        node: RenderNode,
        tree: RenderTree,
        design_context: DesignContext | None = None,
        data_context: RuntimeDataContext | None = None,
    ) -> str:
        """
        Render a RenderNode and all of its descendants.
        """

        contexts = self._resolve_data_context(
            node,
            data_context,
        )

        merged =  "".join(
            self._render_node(
                node,
                tree,
                design_context,
                context,
            )
            for context in contexts
        )
        return merged

    def _render_node(
        self,
        node: RenderNode,
        tree: RenderTree,
        design_context: DesignContext | None = None,
        data_context: RuntimeDataContext | None = None,
    ) -> str:
        """
        Render a RenderNode and all of its descendants.
        """
        component = self._resolve_component(node)

        tag = component.resolve_html_tag(
            dict(node.values),
        )

        if tag is None:
            content = self._render_content(
                component,
                node,
                tree,
                design_context,
                data_context
            )
            return content

        attributes = self._render_attributes(
            component,
            node.values,
            node.style,
            design_context,
            data_context
        )

        content = self._render_content(
            component,
            node,
            tree,
            design_context,
            data_context
        )

        if tag.lower() in self.VOID_ELEMENTS:
            return f"<{tag}{attributes}>"

        return (
            f"<{tag}{attributes}>"
            f"{content}"
            f"</{tag}>"
        )

    def _resolve_data_context(
        self,
        node: RenderNode,
        inherited_context: RuntimeDataContext | None,
    ) -> tuple[RuntimeDataContext, ...]:
        if node.data_context is None:
            if inherited_context is None:
                return (
                    RuntimeDataContext(),
                )

            return (
                inherited_context,
            )

        result = self.data_context_executor.execute(
            node.data_context,
            inherited_context or RuntimeDataContext(),
        )
        return result.contexts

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
        style: Style,
        design_context: DesignContext | None = None,
        data_context: RuntimeDataContext | None = None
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
                data_context
            )

            if rendered:
                rendered_attributes.append(rendered)

        rendered_attributes.append(f'class="{component.metadata.identifier}"')

        if design_context and style:
            compiled_style = design_context.compile_style(style)
            if compiled_style.strip() != "":
                rendered_attributes.append(f'style="{compiled_style}"')                

        if not rendered_attributes:
            return ""

        return " " + " ".join(
            rendered_attributes,
        )

    def _render_attribute(
        self,
        name: str,
        value: Any,
        data_context: RuntimeDataContext | None = None
    ) -> str:
        if value is None:
            return ""

        if isinstance(value, bool):
            if not value:
                return ""

            return name

        return (
            f'{name}="{escape(self.data_value_resolver.resolve(str(value), data_context), quote=True)}"'
        )

    def _render_content(
        self,
        component: Component,
        node: RenderNode,
        tree: RenderTree,
        design_context: DesignContext | None = None,
        data_context: RuntimeDataContext | None = None,
    ) -> str:
        if component.content_field is not None:
            value = node.values.get(
                component.content_field,
            )

            if value is not None:
                return self.data_value_resolver.resolve(
                    escape(
                        str(value)
                    ),
                    data_context
                )

        # try:
        return self._render_children(node, tree, design_context, data_context)
        # except:
        #     raise RenderTreeValidationError(
        #         f"Failed to render child '{node.component_id}'"
        #     )

    def _render_children(
        self,
        node: RenderNode,
        tree: RenderTree,
        design_context: DesignContext | None = None,
        data_context: RuntimeDataContext | None = None,
    ) -> str:
        return "".join(
            self.render_node(child, tree, design_context, data_context)
            for child in tree.get_children(node.id)
        )