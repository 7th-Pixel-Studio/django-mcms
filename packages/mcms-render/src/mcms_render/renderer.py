"""
HTML renderer for django-mcms.

This module defines the renderer responsible for recursively converting
RenderTrees into HTML.
"""

from collections.abc import Mapping
from html import escape
from typing import Any

from django.http import HttpRequest
from django.middleware.csrf import get_token
from django.utils.html import format_html

from mcms_components.component import Component
from mcms_content.fields.base import Field
from mcms_core.registry import Registry

from mcms_render.node import RenderNode
from mcms_render.tree import RenderTree
from mcms_design import Style, DesignContext
from mcms_data import (
    RuntimeDataContext,
    DataContextExecutor,
    DataValueResolver
)

from mcms_core.event_collector import MCMSEventCollector
from mcms_core.events import Severity, format_exception_traceback

import logging

logger = logging.getLogger(__name__)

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
        data_context_executor: DataContextExecutor,
        csrf_context: dict[str, object] | None = None
    ) -> None:
        self.component_registry = component_registry
        self.data_context_executor = data_context_executor
        self.csrf_context = csrf_context

    def render(
        self,
        tree: RenderTree,
        design_context: DesignContext | None = None,
        request: HttpRequest | None = None,
        event_collector: MCMSEventCollector | None = None,
        csrf_context: dict[str, object] | None = None
    ) -> str:
        """
        Render an entire RenderTree into HTML.

        The tree is validated before rendering.
        """
        self.csrf_context = csrf_context
        tree.validate(self.component_registry)

        data_context = None

        if request:
            data_context = RuntimeDataContext()
            data_context.request = request

        return self.render_node(tree.root, tree, design_context, data_context, event_collector=event_collector)

    def render_node(
        self,
        node: RenderNode,
        tree: RenderTree,
        design_context: DesignContext | None = None,
        data_context: RuntimeDataContext | None = None,
        event_collector: MCMSEventCollector | None = None 
    ) -> str:
        """
        Render a RenderNode and all of its descendants.
        """

        contexts = self._resolve_data_context(
            node,
            data_context,
            event_collector=event_collector
        )

        merged =  "".join(
            self._render_node(
                node,
                tree,
                design_context,
                context,
                event_collector=event_collector
            )
            for context in contexts
        )
        return merged

    def render_csrf_input(self) -> str:
        """Render the hidden CSRF input for a POST form."""
        if not self.csrf_context:
            return ""
                    
        token = self.csrf_context.get("csrf_token")

        if not isinstance(token, str) or not token:
            raise ValueError("A CSRF token is required for POST forms.")

        return str(
            format_html(
                '<input type="hidden" name="csrfmiddlewaretoken" value="{}">',
                token,
            )
        )

    def _render_node(
        self,
        node: RenderNode,
        tree: RenderTree,
        design_context: DesignContext | None = None,
        data_context: RuntimeDataContext | None = None,
        event_collector: MCMSEventCollector | None = None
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
                data_context,
                event_collector=event_collector
            )
            return content

        attributes = self._render_attributes(
            component,
            node.values,
            node.style,
            design_context,
            data_context,
            event_collector=event_collector
        )

        content = ""

        if (tag == "form"):
            content = self.render_csrf_input()

        content += self._render_content(
            component,
            node,
            tree,
            design_context,
            data_context,
            event_collector=event_collector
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
        event_collector: MCMSEventCollector | None = None
    ) -> tuple[RuntimeDataContext, ...]:
        if node.data_context is None:
            if inherited_context is None:
                return (
                    RuntimeDataContext(),
                )

            return (
                inherited_context,
            )

        try:
            result = self.data_context_executor.execute(
                node.data_context,
                inherited_context or RuntimeDataContext(),
            )
        except Exception as e:
            if event_collector:
                event = event_collector.emit(
                    severity=Severity.WARNING,
                    code="render_operation_failed",
                    message=str(e),
                    operation="render",
                    details="Data Context Executor Failed",
                    traceback=format_exception_traceback(e),
                )
            else:
                logger.error(
                    "%s failed: %s\n%s",
                    "render",
                    str(e),
                    format_exception_traceback(e)
                )
            return [inherited_context or RuntimeDataContext()]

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
        data_context: RuntimeDataContext | None = None,
        event_collector: MCMSEventCollector | None = None
    ) -> str:
        rendered_attributes: list[str] = []

        for attribute_name, field_name in (
            component.attribute_fields.items()
        ):
            if field_name not in values:
                continue

            value = values[field_name]

            rendered = self._render_attribute(
                component.fields[attribute_name],
                attribute_name,
                value,
                data_context,
                event_collector = event_collector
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
        component_field: Field,
        name: str,
        value: Any,
        data_context: RuntimeDataContext | None = None,
        event_collector: MCMSEventCollector | None = None
    ) -> str:
        if value is None:
            return ""

        if isinstance(value, bool):
            if not value:
                return ""

            return name

        result = ""
        resolved_value = None

        try:
            as_string=False
            resolved_value = self.data_value_resolver.resolve(str(value), data_context)
            render_value = component_field.to_js(resolved_value)
            if component_field.metadata.python_type == str:
                as_string = True
            if component_field.metadata.python_type == bool:
                if render_value:
                    result = f'{name}'
            else:
                result=f'{name}={'"' if as_string else ''}{render_value}{'"' if as_string else ''}'
        except Exception as e:
            if event_collector:
                event_collector.emit(
                    severity=Severity.WARNING,
                    code="render_operation_failed",
                    message=str(e),
                    operation="render",
                    details="Data Value Resolver Failed",
                    traceback=format_exception_traceback(e),
                )
            else:
                logger.error(
                    "%s failed: %s\n%s",
                    "render",
                    str(e),
                    format_exception_traceback(e)
                )
            result=f"Failed to Resolve Context Data"

        return (
            result
        )

    def _render_content(
        self,
        component: Component,
        node: RenderNode,
        tree: RenderTree,
        design_context: DesignContext | None = None,
        data_context: RuntimeDataContext | None = None,
        event_collector: MCMSEventCollector | None = None
    ) -> str:
        main_value = ""
        if component.content_field is not None:
            value = node.values.get(
                component.content_field,
            )

            if value is not None:
                try:
                    main_value += self.data_value_resolver.resolve(
                        escape(
                            str(value)
                        ),
                        data_context
                    )
                except Exception as e:
                    if event_collector:
                        event_collector.emit(
                            severity=Severity.WARNING,
                            code="render_operation_failed",
                            message=str(e),
                            operation="render",
                            details="Data Value Resolver Failed",
                            traceback=format_exception_traceback(e),
                        )
                    else:
                        logger.error(
                            "%s failed: %s\n%s",
                            "render",
                            str(e),
                            format_exception_traceback(e)
                        )
                    main_value += "Failed to Resolve Data"

        return main_value + self._render_children(node, tree, design_context, data_context, event_collector=event_collector)

    def _render_children(
        self,
        node: RenderNode,
        tree: RenderTree,
        design_context: DesignContext | None = None,
        data_context: RuntimeDataContext | None = None,
        event_collector: MCMSEventCollector | None = None
    ) -> str:
        return "".join(
            self.render_node(child, tree, design_context, data_context, event_collector=event_collector)
            for child in tree.get_children(node.id)
        )