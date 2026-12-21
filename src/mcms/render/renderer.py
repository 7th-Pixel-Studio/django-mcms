"""
HTML renderer for django-mcms.

The renderer turns a :class:`~mcms.render.tree.RenderTree` into HTML. It does
not stop at the first problem:

* **Each node is rendered inside its own error boundary.** A node whose
  component is unknown, whose values are invalid, or whose rendering raises is
  left out (with its children); the rest of the page still renders. What is
  shown in its place depends on the :class:`RenderMode`.
* **Smaller problems degrade one part of a node.** An attribute whose data
  cannot be resolved is left out, content that cannot be resolved is left
  empty, a style that cannot be compiled is dropped, and a failing data context
  falls back to the parent's data.

Every problem is reported as an event (see :mod:`mcms.core.event_codes`) with
the node and component ids and an error id, and logged to ``mcms.events``.
Only a structurally broken tree (a cycle, a missing root) stops the render: it
raises :class:`~mcms.render.exceptions.RenderTreeValidationError`, which the
runtime turns into an error page.
"""

from __future__ import annotations

import logging
from collections.abc import Mapping
from contextvars import ContextVar
from dataclasses import dataclass, replace
from enum import StrEnum
from html import escape
from typing import TYPE_CHECKING, Any

from django.http import HttpRequest
from django.utils.html import format_html

from mcms.components.component import Component
from mcms.components.components.navigation.menu import (
    MENU_COMPONENT,
    MENU_FIELD,
    MENU_TOGGLE_FIELD,
)
from mcms.components.components.structure.shared_section import (
    SECTION_FIELD,
    SHARED_SECTION_COMPONENT,
)
from mcms.components.global_fields import (
    ACCESS_FIELD,
    MOTION_DELAY_FIELD,
    MOTION_DURATION_FIELD,
    MOTION_FIELD,
    MOTION_TRIGGER_FIELD,
    NO_TRANSLATE_FIELD,
    VARIANT_FIELD,
)
from mcms.content.fields.base import Field
from mcms.content.fields.string.base import BaseStringField
from mcms.core.access import (
    GUEST,
    OPEN,
    AccessRule,
    AccessRuleError,
    Viewer,
    ViewerData,
    note_viewer_used,
    tracking_viewer_use,
)
from mcms.core.constants import FORM_HONEYPOT_FIELD
from mcms.core.event_codes import EventCode
from mcms.core.event_collector import MCMSEventCollector
from mcms.core.events import MCMSEvent, Severity, format_exception_traceback
from mcms.core.exceptions import RegistryItemNotFoundError
from mcms.data.contexts.base import DataContext
from mcms.data.contexts.executor import DataContextExecutor
from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.data.exceptions import DataExpressionError, DataNotFoundError
from mcms.data.expressions.resolver import DataValueResolver
from mcms.data.query import unknown_query_keys
from mcms.design.checker import check_element_style
from mcms.design.context import DesignContext
from mcms.design.motion import (
    DEFAULT_TRIGGER,
    MOTION_ATTRIBUTE,
    MOTION_CLASS,
    MOTION_DURATION,
    MOTION_NAME,
    MOTION_TRIGGERS,
    effect_class,
)
from mcms.design.styles.style import Style
from mcms.render.element_styles import (
    css_identifier,
    element_rules,
    needs_rules,
    style_element,
)
from mcms.render.exceptions import (
    InvalidComponentReferenceError,
    RenderNodeValidationError,
)
from mcms.render.menus import menu_html, visible_links
from mcms.render.node import RenderNode
from mcms.render.protocols import (
    ComponentLookup,
    ImageLookup,
    MenuLookup,
    SectionLookup,
)
from mcms.render.safety import is_unsafe_url
from mcms.render.tree import RenderTree

if TYPE_CHECKING:
    from mcms.files.images import ImageDetails

logger = logging.getLogger(__name__)


class RenderMode(StrEnum):
    """What the renderer shows in place of a node that failed."""

    #: Visitors' pages: the node is left out. With ``DEBUG`` on, an HTML
    #: comment carrying the error id marks where it was.
    PUBLIC = "public"
    #: The editor canvas: a visible placeholder names the node and the problem,
    #: so the editor can select and fix it.
    EDITOR = "editor"
    #: Tests and checks: the original exception is raised.
    STRICT = "strict"


#: CSS class of the placeholder shown in the editor for a failed node.
ERROR_PLACEHOLDER_CLASS = "mcms-render-error"

#: CSS class of the note the editor shows for a shared section it cannot show.
SECTION_NOTE_CLASS = "mcms-section-note"

_PLACEHOLDER_STYLE = (
    "border:2px dashed #b91c1c;background:#fef2f2;color:#7f1d1d;"
    "padding:8px 12px;font:14px/1.4 system-ui,sans-serif;"
)

#: The CSRF context of the render in progress. A context variable (not an
#: attribute on the shared Renderer) keeps concurrent requests apart, so one
#: visitor's CSRF token can never be written into another visitor's form.
_csrf_context: ContextVar[Mapping[str, object] | None] = ContextVar(
    "mcms_render_csrf_context", default=None
)

#: The mode of the render in progress. ``render_node`` called on its own (not
#: through ``render``) keeps the historical behaviour of raising.
_render_mode: ContextVar[RenderMode] = ContextVar(
    "mcms_render_mode", default=RenderMode.STRICT
)

#: Whether the render in progress may write debugging hints into public HTML.
_render_debug: ContextVar[bool] = ContextVar("mcms_render_debug", default=False)

#: The viewer of the render in progress (who sees which elements).
_viewer: ContextVar[Viewer] = ContextVar("mcms_render_viewer", default=GUEST)

#: Where the render in progress finds shared sections (none: they show nothing).
_sections: ContextVar[SectionLookup | None] = ContextVar(
    "mcms_render_sections", default=None
)

#: Where the render in progress finds menus (none: they show nothing).
_menus: ContextVar[MenuLookup | None] = ContextVar("mcms_render_menus", default=None)

#: The path of the page being rendered, for the menus' current page.
_current_path: ContextVar[str] = ContextVar("mcms_render_current_path", default="")

#: Whether a shared section is being rendered (a section cannot hold another).
_in_section: ContextVar[bool] = ContextVar("mcms_render_in_section", default=False)

#: The data every element starts with (URL, query, viewer): a shared section
#: is rendered with it, never with the data of the page around it.
_root_data: ContextVar[RuntimeDataContext | None] = ContextVar(
    "mcms_render_root_data", default=None
)

#: Library images already looked up in the render in progress, by URL.
_images: ContextVar[dict[str, ImageDetails | None] | None] = ContextVar(
    "mcms_render_images", default=None
)


@dataclass
class RenderReport:
    """What a render found out, for the response (filled in by ``render``)."""

    #: The HTML depends on who is looking (an access rule, the viewer's
    #: fields, a data source that depends on the viewer): it must not be
    #: cached for everyone.
    viewer_dependent: bool = False


def _debug_enabled() -> bool:
    """Return Django's ``DEBUG`` setting, or ``False`` if settings are absent."""
    try:
        from django.conf import settings

        return bool(getattr(settings, "DEBUG", False))
    except Exception:  # ImproperlyConfigured outside a Django project
        return False


def _looks_up_request_data(context: DataContext) -> bool:
    """Whether the lookup's value comes from the URL or the query string."""
    lookup = (context.query or {}).get("lookup")
    value = str(lookup.get("value", "")) if isinstance(lookup, dict) else ""
    return "--url." in value or "--query." in value


def _is_lookup(context: DataContext) -> bool:
    """Whether ``context`` fetches one record by a lookup."""
    return context.type == "Internal" and bool((context.query or {}).get("lookup"))


def _access_attributes(values: Mapping[str, Any]) -> list[str]:
    """
    In the editor, mark an element that has an access rule, so the canvas can
    outline it and hide it in **Preview as** (``data-mcms-access``…).
    """
    audience = values.get(ACCESS_FIELD)
    if not audience or audience == str(OPEN.audience):
        return []
    attributes = [f'data-mcms-access="{escape(str(audience), quote=True)}"']
    groups = values.get("access_groups")
    if audience == "groups" and groups:
        attributes.append(
            f'data-mcms-access-groups="{escape(str(groups), quote=True)}"'
        )
    return attributes


def _emit(
    event_collector: MCMSEventCollector | None,
    *,
    severity: Severity,
    code: EventCode,
    message: str,
    node: RenderNode | None = None,
    field: str | None = None,
    error: BaseException | None = None,
    details: str | None = None,
) -> MCMSEvent:
    """
    Record a render event.

    Without a collector a temporary one is used, so the event is still logged
    and still gets an error id.
    """
    collector = event_collector if event_collector is not None else MCMSEventCollector()
    return collector.emit(
        severity=severity,
        code=code,
        message=message,
        operation="render",
        details=details,
        traceback=format_exception_traceback(error) if error is not None else None,
        node_id=str(node.id) if node is not None else None,
        component_id=node.component_id if node is not None else None,
        field=field,
    )


class Renderer:
    """
    Render RenderTrees into HTML.

    The renderer resolves Component definitions through the component registry
    and recursively renders RenderNodes. Components define the semantics of
    their values through ``html_tag``, ``attribute_fields`` and
    ``content_field``; the renderer interprets those definitions but contains
    no component-specific logic.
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
        component_registry: ComponentLookup,
        data_context_executor: DataContextExecutor,
        csrf_context: Mapping[str, object] | None = None,
        image_lookup: ImageLookup | None = None,
    ) -> None:
        self.component_registry = component_registry
        self.data_context_executor = data_context_executor
        # Finds library images behind <img src>, for srcset, size, alt text
        # and focal point. Without it, images are written as they are.
        self.image_lookup = image_lookup
        # Default used only when render() is called without a csrf_context.
        self.csrf_context = csrf_context

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def render(
        self,
        tree: RenderTree,
        design_context: DesignContext | None = None,
        request: HttpRequest | None = None,
        event_collector: MCMSEventCollector | None = None,
        csrf_context: Mapping[str, object] | None = None,
        mode: RenderMode = RenderMode.PUBLIC,
        url_parameters: Mapping[str, str] | None = None,
        viewer: Viewer | None = None,
        report: RenderReport | None = None,
        sections: SectionLookup | None = None,
        menus: MenuLookup | None = None,
        plugin_settings: Mapping[str, Mapping[str, Any]] | None = None,
    ) -> str:
        """
        Render an entire RenderTree into HTML.

        Parameters
        ----------
        tree:
            The tree to render. Its structure is validated first.
        design_context:
            Compiles node styles; without it styles are not rendered.
        request:
            Made available to data expressions (``--request.…--``).
        event_collector:
            Receives every problem found. Use one per request.
        csrf_context:
            Supplies ``csrf_token`` for POST forms.
        mode:
            What to show for a node that fails (see :class:`RenderMode`).
        url_parameters:
            Values of the page path's parameters, readable as ``--url.<name>--``.
            URL query parameters are readable as ``--query.<name>--``.
        viewer:
            Who the page is for (:func:`mcms.core.access.viewer_for`): decides
            which elements with an access rule are shown, and is readable as
            ``--viewer.<field>--``. Without one, a guest. The editor passes
            :data:`~mcms.core.access.EVERYTHING` to show every element.
        report:
            Filled in with what the render found out (whether it depends on
            the viewer).
        sections:
            Where shared section elements find their section (the site's
            published sections). Without it they show nothing.
        menus:
            Where menu elements find their menu (the site's menus). Without
            it they show nothing. The request's path marks the current page.
        plugin_settings:
            The setting values of the plugins that are on
            (``{plugin: {setting: value}}``), readable as
            ``--plugin.<plugin>.<setting>--``.

        Raises
        ------
        RenderTreeValidationError
            If the tree's structure is broken; no HTML can be produced.
        DataNotFoundError
            If a data context marked ``required`` found nothing (a 404).
        """
        csrf_token = _csrf_context.set(
            csrf_context if csrf_context is not None else self.csrf_context
        )
        mode_token = _render_mode.set(mode)
        debug_token = _render_debug.set(mode is RenderMode.PUBLIC and _debug_enabled())
        rules_token = element_rules.set({})
        who = viewer if viewer is not None else GUEST
        viewer_token = _viewer.set(who)
        images_token = _images.set({})
        sections_token = _sections.set(sections)
        menus_token = _menus.set(menus)
        path_token = _current_path.set(request.path if request is not None else "")
        in_section_token = _in_section.set(False)
        root_data_token = _root_data.set(None)
        try:
            # Structure only: node values are checked per node, inside each
            # node's error boundary, so one bad node cannot stop the page.
            tree.validate()

            query: dict[str, str] = {}
            if request is not None:
                query = {key: request.GET.get(key, "") for key in request.GET}
            data_context = RuntimeDataContext(
                {
                    "url": dict(url_parameters or {}),
                    "query": query,
                    "viewer": ViewerData(who.as_data()),
                    "plugin": {
                        identifier: dict(values)
                        for identifier, values in (plugin_settings or {}).items()
                    },
                },
                request=request,
                viewer=who,
            )
            _root_data.set(data_context)

            with tracking_viewer_use() as used:
                html = self.render_node(
                    tree.root,
                    tree,
                    design_context,
                    data_context,
                    event_collector=event_collector,
                )
            if report is not None:
                report.viewer_dependent = bool(used)
            # Element styles with states or responsive rules (see
            # mcms.render.element_styles), after the elements they style.
            return html + style_element(element_rules.get() or {})
        finally:
            _root_data.reset(root_data_token)
            _in_section.reset(in_section_token)
            _current_path.reset(path_token)
            _menus.reset(menus_token)
            _sections.reset(sections_token)
            _images.reset(images_token)
            _viewer.reset(viewer_token)
            element_rules.reset(rules_token)
            _render_debug.reset(debug_token)
            _render_mode.reset(mode_token)
            _csrf_context.reset(csrf_token)

    def render_node(
        self,
        node: RenderNode,
        tree: RenderTree,
        design_context: DesignContext | None = None,
        data_context: RuntimeDataContext | None = None,
        event_collector: MCMSEventCollector | None = None,
    ) -> str:
        """
        Render a RenderNode and all of its descendants, once per data context.

        This is the per-node error boundary: if the node fails, an event is
        recorded and the result of :meth:`render_failed_node` is returned in
        its place (in ``STRICT`` mode the exception is re-raised).
        """
        mode = _render_mode.get()
        if not self._may_see(node, event_collector):
            return ""
        try:
            contexts = self._resolve_data_context(
                node, data_context, event_collector=event_collector
            )
            return "".join(
                self._render_node(
                    node, tree, design_context, context, event_collector=event_collector
                )
                for context in contexts
            )
        except (RecursionError, DataNotFoundError):
            # A missing required record makes the whole page a 404.
            raise
        except Exception as error:
            if mode is RenderMode.STRICT:
                raise
            event = _emit(
                event_collector,
                severity=Severity.ERROR,
                code=self._classify_failure(error),
                message=self._failure_message(node, error),
                node=node,
                error=error,
            )
            return self.render_failed_node(node, event, mode)

    def _may_see(
        self, node: RenderNode, event_collector: MCMSEventCollector | None
    ) -> bool:
        """
        Whether the viewer may see ``node`` (its ``access`` values).

        A rule that is not valid hides the node (and is reported): a mistake
        never shows content to more people than intended.
        """
        if not node.values.get(ACCESS_FIELD) or node.values.get(ACCESS_FIELD) == str(
            OPEN.audience
        ):
            return True
        note_viewer_used()
        try:
            rule = AccessRule.from_values(node.values)
        except AccessRuleError as error:
            _emit(
                event_collector,
                severity=Severity.WARNING,
                code=EventCode.RENDER_ACCESS_INVALID,
                message=f"The element's access rule is not valid, so it is hidden: {error}",
                node=node,
                field=ACCESS_FIELD,
            )
            return _viewer.get().sees_everything
        return rule.allows(_viewer.get())

    def render_failed_node(
        self, node: RenderNode, event: MCMSEvent, mode: RenderMode
    ) -> str:
        """Return the HTML shown in place of a node that failed to render."""
        if mode is RenderMode.EDITOR:
            return str(
                format_html(
                    # ``id`` lets the editor select the node (to fix or remove
                    # it); the inline style keeps it visible under any theme.
                    '<div id="{}" class="{}" data-node-id="{}" data-error-id="{}"'
                    ' role="alert" style="{}">{}</div>',
                    str(node.id),
                    ERROR_PLACEHOLDER_CLASS,
                    str(node.id),
                    event.id,
                    _PLACEHOLDER_STYLE,
                    event.message,
                )
            )
        if _render_debug.get():
            # The id is a UUID, so it cannot end the comment early.
            return f"<!-- mcms: node {node.id} failed, error id {event.id} -->"
        return ""

    def render_csrf_input(self) -> str:
        """
        Render the hidden inputs of a POST form: the CSRF token, then the
        spam trap (a field people do not see and bots fill in).
        """
        csrf_context = _csrf_context.get()
        if not csrf_context:
            return ""

        token = csrf_context.get("csrf_token")

        if not isinstance(token, str) or not token:
            raise ValueError("A CSRF token is required for POST forms.")

        return str(
            format_html(
                '<input type="hidden" name="csrfmiddlewaretoken" value="{}">'
                # Off-screen rather than type=hidden (bots skip hidden fields);
                # out of the tab order and hidden from screen readers.
                '<div aria-hidden="true" style="position:absolute;left:-10000px;'
                'top:auto;width:1px;height:1px;overflow:hidden">'
                '<label>Leave this field empty <input type="text" name="{}" '
                'value="" tabindex="-1" autocomplete="off"></label></div>',
                token,
                FORM_HONEYPOT_FIELD,
            )
        )

    # ------------------------------------------------------------------
    # Node rendering
    # ------------------------------------------------------------------

    def _render_node(
        self,
        node: RenderNode,
        tree: RenderTree,
        design_context: DesignContext | None = None,
        data_context: RuntimeDataContext | None = None,
        event_collector: MCMSEventCollector | None = None,
    ) -> str:
        """Render one node with one data context, and its descendants."""
        component = self._resolve_component(node)
        try:
            component.validate_values(node.values)
        except Exception as error:
            raise RenderNodeValidationError(str(error)) from error

        tag = component.resolve_html_tag(dict(node.values))

        if tag is None:
            return self._render_content(
                component,
                node,
                tree,
                design_context,
                data_context,
                event_collector=event_collector,
            )

        attributes = self._render_attributes(
            component,
            node.values,
            node.style,
            design_context,
            data_context,
            event_collector=event_collector,
            node=node,
        )

        content = ""

        if tag == "form" and str(node.values.get("method") or "post").lower() not in (
            "get",
            "dialog",
        ):
            # Only forms that POST need the token; a GET form (a search box)
            # would put it in the URL.
            content = self.render_csrf_input()

        if tag.lower() in self.VOID_ELEMENTS:
            return f"<{tag}{attributes}>"

        if node.component_id == MENU_COMPONENT:
            menu = self._render_menu(node, event_collector)
            return f"<{tag}{attributes}>{menu}</{tag}>"

        if node.component_id == SHARED_SECTION_COMPONENT:
            # The section's own content, never the node's children.
            section = self._render_shared_section(node, design_context, event_collector)
            return f"<{tag}{attributes}>{section}</{tag}>"

        content += self._render_content(
            component,
            node,
            tree,
            design_context,
            data_context,
            event_collector=event_collector,
        )

        return f"<{tag}{attributes}>{content}</{tag}>"

    def _resolve_data_context(
        self,
        node: RenderNode,
        inherited_context: RuntimeDataContext | None,
        event_collector: MCMSEventCollector | None = None,
    ) -> tuple[RuntimeDataContext, ...]:
        """
        Return the data contexts the node is rendered with (one per item).

        - A data context without a source or a name yet (being set up in the
          editor) loads nothing: the node is rendered with its inherited data.
        - A *required* context that finds nothing, or whose query fails, makes
          the page a 404 (``DataNotFoundError``); a failure is also reported,
          so a misconfigured query can be found in the log (C59).
        - On the editor canvas, a lookup that finds nothing (a page such as
          ``/dest/<title>/`` has no URL parameters there) shows the source's
          first record instead, so the page can be designed (C60).
        """
        inherited = inherited_context or RuntimeDataContext()
        context = node.data_context
        if (
            context is None
            or not str(context.source or "").strip()
            or not str(context.context or "").strip()
        ):
            return (inherited,)

        required = bool((context.query or {}).get("required"))
        ignored = unknown_query_keys(context.query)
        if ignored and _render_mode.get() is RenderMode.EDITOR:
            # Kept for a project's own resolver; MCMS's queries skip them.
            _emit(
                event_collector,
                severity=Severity.INFO,
                code=EventCode.RENDER_QUERY_KEYS_IGNORED,
                message=(
                    f"The query's {', '.join(ignored)} "
                    f"{'is' if len(ignored) == 1 else 'are'} not used by MCMS's "
                    "data sources and was ignored."
                ),
                node=node,
            )
        preview = _render_mode.get() is RenderMode.EDITOR and _is_lookup(context)
        try:
            result = self.data_context_executor.execute(context, inherited)
        except DataNotFoundError:
            if preview:
                return self._preview_first_record(context, inherited)
            # A required record is missing: the page is a 404, not a warning.
            raise
        except Exception as error:
            if (
                preview
                and isinstance(error, DataExpressionError)
                and _looks_up_request_data(context)
            ):
                # --url.title-- has no value on the canvas: expected, quiet.
                return self._preview_first_record(context, inherited)
            _emit(
                event_collector,
                severity=Severity.WARNING,
                code=EventCode.RENDER_DATA_CONTEXT_FAILED,
                message=f"The node's data could not be loaded: {error}",
                node=node,
                error=error,
            )
            if preview:
                # Reported above; the canvas still shows an example record.
                return self._preview_first_record(context, inherited)
            if required and _render_mode.get() is RenderMode.PUBLIC:
                raise DataNotFoundError(
                    f"The required data '{context.context}' could not be loaded."
                ) from error
            return (inherited,)

        contexts = tuple(result.contexts)
        if not contexts and preview:
            return self._preview_first_record(context, inherited)
        return contexts

    def _preview_first_record(
        self, context: DataContext, inherited: RuntimeDataContext
    ) -> tuple[RuntimeDataContext, ...]:
        """
        Return the context with the source's first record, for the canvas.

        The lookup is dropped and the first record (in the source's order) is
        used; if even that fails, the node is shown without data.
        """
        query = {
            key: value
            for key, value in (context.query or {}).items()
            if key not in {"lookup", "required", "pagination"}
        }
        query["limit"] = 1
        try:
            result = self.data_context_executor.execute(
                replace(context, query=query), inherited
            )
        except Exception:
            return (inherited,)
        return tuple(result.contexts) or (inherited,)

    def _resolve_component(self, node: RenderNode) -> Component:
        """
        Return the node's component.

        Raises
        ------
        InvalidComponentReferenceError
            If no component is registered under the node's ``component_id``.
        """
        try:
            return self.component_registry.get(node.component_id)
        except (RegistryItemNotFoundError, KeyError) as error:
            raise InvalidComponentReferenceError(
                f"Component '{node.component_id}' is not registered."
            ) from error

    def _render_attributes(
        self,
        component: Component,
        values: Mapping[str, Any],
        style: Style | None,
        design_context: DesignContext | None = None,
        data_context: RuntimeDataContext | None = None,
        event_collector: MCMSEventCollector | None = None,
        node: RenderNode | None = None,
    ) -> str:
        """Render the attributes of a node's opening tag, with a leading space."""
        rendered_attributes: list[str] = []
        # Where each attribute is in rendered_attributes, by name.
        positions: dict[str, int] = {}

        for attribute_name, field_name in component.attribute_fields.items():
            if field_name not in values:
                continue

            rendered = self._render_attribute(
                component.fields[field_name],
                attribute_name,
                values[field_name],
                data_context,
                event_collector=event_collector,
                node=node,
            )

            if rendered:
                positions[attribute_name] = len(rendered_attributes)
                rendered_attributes.append(rendered)

        focal_point = ""
        if component.html_tag == "img" and "src" in positions:
            focal_point = self._add_image_details(
                component, values, data_context, rendered_attributes, positions
            )

        classes = component.metadata.identifier
        variant = values.get(VARIANT_FIELD)
        if variant and variant in component.metadata.variants:
            classes += f" {component.metadata.identifier}--{variant}"
        motion: tuple[str, str] | None = None
        if design_context is not None:
            classes += self._effect_classes(
                design_context, style, event_collector, node
            )
            motion = self._motion(design_context, values, event_collector, node)
            if motion is not None:
                classes += f" {MOTION_CLASS}"
        rendered_attributes.append(f'class="{escape(classes, quote=True)}"')
        if values.get(NO_TRANSLATE_FIELD) is True:
            rendered_attributes.append('translate="no"')
        if motion is not None:
            rendered_attributes.append(f'{MOTION_ATTRIBUTE}="{motion[0]}"')
        if _render_mode.get() is RenderMode.EDITOR:
            rendered_attributes.extend(_access_attributes(values))

        inline = ""
        if design_context is not None and style is not None and needs_rules(style):
            if not self._collect_rules(
                design_context, style, values, event_collector, node
            ):
                # Without rules (no id, or not allowed): the properties stay inline.
                inline = self._compile_style(
                    design_context, style, event_collector, node
                )
        elif design_context is not None and style:
            inline = self._compile_style(design_context, style, event_collector, node)

        inline = inline.strip()
        if motion is not None:
            inline = f"{inline} {motion[1]}".strip() if inline else motion[1]
        if focal_point:
            inline = f"{inline} --mcms-focal: {focal_point};".strip()
        if inline:
            rendered_attributes.append(f'style="{escape(inline, quote=True)}"')

        return " " + " ".join(rendered_attributes)

    def _add_image_details(
        self,
        component: Component,
        values: Mapping[str, Any],
        data_context: RuntimeDataContext | None,
        rendered_attributes: list[str],
        positions: dict[str, int],
    ) -> str:
        """
        Add what the library knows of an ``<img>``'s file; return its focal point.

        ``srcset`` and ``sizes`` (the smaller copies), ``width`` and ``height``
        (so the page does not jump while it loads) and the file's alt text
        when the element has none. Attributes the element sets itself are
        kept. A failed lookup only leaves the image as it is.
        """
        if self.image_lookup is None:
            return ""
        field_name = next(
            (
                field
                for attribute, field in component.attribute_fields.items()
                if attribute == "src"
            ),
            None,
        )
        if field_name is None:
            return ""
        try:
            url = self.data_value_resolver.resolve(
                str(values[field_name]), data_context
            )
            details = self._image_details(str(url))
        except Exception:
            logger.warning("Looking up an image failed.", exc_info=True)
            return ""
        if details is None:
            return ""

        def add(name: str, value: str) -> None:
            if name not in positions:
                positions[name] = len(rendered_attributes)
                rendered_attributes.append(f'{name}="{escape(value, quote=True)}"')

        if details.srcset:
            add("srcset", details.srcset)
            add("sizes", details.sizes)
        if details.width and details.height:
            add("width", str(details.width))
            add("height", str(details.height))
        if details.alt_text:
            position = positions.get("alt")
            if position is None:
                add("alt", details.alt_text)
            elif rendered_attributes[position] in ('alt=""', "alt"):
                rendered_attributes[position] = (
                    f'alt="{escape(details.alt_text, quote=True)}"'
                )
        return details.focal_point

    def _render_menu(
        self, node: RenderNode, event_collector: MCMSEventCollector | None
    ) -> str:
        """
        Return the inside of a menu element: its button and links.

        Links to pages the viewer may not see are left out. A menu that does
        not exist shows nothing (the editor sees a note) and is reported.
        """
        identifier = str(node.values.get(MENU_FIELD) or "").strip()
        lookup = _menus.get()
        links = lookup.menu(identifier) if lookup is not None and identifier else None
        if links is None:
            message = (
                f"The menu {identifier!r} does not exist on this site."
                if identifier
                else "Choose the menu to show (its identifier)."
            )
            _emit(
                event_collector,
                severity=Severity.WARNING,
                code=EventCode.RENDER_MENU_MISSING,
                message=message,
                node=node,
                field=MENU_FIELD,
            )
            if _render_mode.get() is RenderMode.EDITOR:
                return str(
                    format_html(
                        '<p class="{}" style="{}">{}</p>',
                        SECTION_NOTE_CLASS,
                        _PLACEHOLDER_STYLE,
                        message,
                    )
                )
            return ""
        viewer = _viewer.get()

        def allows(rule: AccessRule) -> bool:
            note_viewer_used()
            return rule.allows(viewer)

        return menu_html(
            visible_links(links, allows),
            menu_id=str(node.id),
            toggle_label=str(node.values.get(MENU_TOGGLE_FIELD) or "Menu"),
            current_path=_current_path.get(),
        )

    def _render_shared_section(
        self,
        node: RenderNode,
        design_context: DesignContext | None,
        event_collector: MCMSEventCollector | None,
    ) -> str:
        """
        Return the HTML of the shared section a node places.

        The section is rendered with the data every element starts with (URL,
        query, viewer), not the data of the page around it, so it looks the
        same wherever it is placed. A section inside a section, or one that
        does not exist, shows nothing (the editor sees a note) and is
        reported.
        """
        identifier = str(node.values.get(SECTION_FIELD) or "").strip()
        editor = _render_mode.get() is RenderMode.EDITOR

        def missing(message: str, code: EventCode) -> str:
            _emit(
                event_collector,
                severity=Severity.WARNING,
                code=code,
                message=message,
                node=node,
                field=SECTION_FIELD,
            )
            if editor:
                return str(
                    format_html(
                        '<p class="{}" style="{}">{}</p>',
                        SECTION_NOTE_CLASS,
                        _PLACEHOLDER_STYLE,
                        message,
                    )
                )
            return ""

        if _in_section.get():
            return missing(
                "A shared section cannot hold another shared section; it was left out.",
                EventCode.RENDER_SECTION_NESTED,
            )
        if not identifier:
            return missing(
                "Choose the shared section to show (its identifier).",
                EventCode.RENDER_SECTION_MISSING,
            )
        lookup = _sections.get()
        tree = lookup.section_tree(identifier) if lookup is not None else None
        if tree is None:
            return missing(
                f"The shared section {identifier!r} does not exist on this site "
                "or is not published yet.",
                EventCode.RENDER_SECTION_MISSING,
            )
        token = _in_section.set(True)
        try:
            return self.render_node(
                tree.root,
                tree,
                design_context,
                _root_data.get(),
                event_collector=event_collector,
            )
        finally:
            _in_section.reset(token)

    def _image_details(self, url: str) -> ImageDetails | None:
        """Return the library's details of the image at ``url`` (once per render)."""
        assert self.image_lookup is not None
        cache = _images.get()
        if cache is not None and url in cache:
            return cache[url]
        details = self.image_lookup.image_for_url(url)
        if cache is not None:
            cache[url] = details
        return details

    def _effect_classes(
        self,
        design_context: DesignContext,
        style: Style | None,
        event_collector: MCMSEventCollector | None,
        node: RenderNode | None,
    ) -> str:
        """Return `` effect-<name>`` for each of the style's effects the theme has."""
        if style is None or not style.effects:
            return ""
        classes = ""
        for name in style.effects:
            if MOTION_NAME.fullmatch(name) and name in design_context.effects:
                classes += f" {effect_class(name)}"
            else:
                _emit(
                    event_collector,
                    severity=Severity.WARNING,
                    code=EventCode.RENDER_MOTION_IGNORED,
                    message=f"The theme has no effect {name!r}; it was left out.",
                    node=node,
                )
        return classes

    def _motion(
        self,
        design_context: DesignContext,
        values: Mapping[str, Any],
        event_collector: MCMSEventCollector | None,
        node: RenderNode | None,
    ) -> tuple[str, str] | None:
        """
        Return the element's animation as (trigger, CSS custom properties).

        ``None`` without an animation, or when the theme does not have it.
        A duration or delay that is not one is left out (with a warning); the
        animation still plays. Every value written is checked first, so it
        cannot leave the ``style`` attribute.
        """
        name = values.get(MOTION_FIELD)
        if not name:
            return None
        if (
            not isinstance(name, str)
            or not MOTION_NAME.fullmatch(name)
            or name not in design_context.animations
        ):
            _emit(
                event_collector,
                severity=Severity.WARNING,
                code=EventCode.RENDER_MOTION_IGNORED,
                message=f"The theme has no animation {name!r}; it was left out.",
                node=node,
                field=MOTION_FIELD,
            )
            return None
        trigger = values.get(MOTION_TRIGGER_FIELD) or DEFAULT_TRIGGER
        if trigger not in MOTION_TRIGGERS:
            trigger = DEFAULT_TRIGGER
        properties = [f"--mcms-motion-name: {name};"]
        for field_name, variable in (
            (MOTION_DURATION_FIELD, "--mcms-motion-duration"),
            (MOTION_DELAY_FIELD, "--mcms-motion-delay"),
        ):
            value = str(values.get(field_name) or "").strip()
            if not value:
                continue
            if MOTION_DURATION.fullmatch(value):
                properties.append(f"{variable}: {value};")
            else:
                _emit(
                    event_collector,
                    severity=Severity.WARNING,
                    code=EventCode.RENDER_MOTION_IGNORED,
                    message=(
                        f"{value!r} is not a duration (600ms or 0.6s); it was left out."
                    ),
                    node=node,
                    field=field_name,
                )
        return str(trigger), " ".join(properties)

    def _collect_rules(
        self,
        design_context: DesignContext,
        style: Style,
        values: Mapping[str, Any],
        event_collector: MCMSEventCollector | None,
        node: RenderNode | None,
    ) -> bool:
        """
        Compile a style with states or responsive rules for the element's id.

        Returns whether the rules were collected; if not (the element has no
        plain id, or the style is not allowed), a warning is recorded and the
        caller writes the properties inline.
        """
        # Every node's ``id`` value is its UUID (RenderNode enforces it).
        element_id = values.get("id") or (str(node.id) if node is not None else None)
        if not isinstance(element_id, str) or not element_id:
            _emit(
                event_collector,
                severity=Severity.WARNING,
                code=EventCode.RENDER_STYLE_FAILED,
                message=(
                    "The element's states and responsive styles need a fixed id; "
                    "only its properties were applied."
                ),
                node=node,
            )
            return False
        problems = [
            problem
            for problem in check_element_style(style.serialize())
            if problem.level == "error"
        ]
        if problems:
            _emit(
                event_collector,
                severity=Severity.WARNING,
                code=EventCode.RENDER_STYLE_FAILED,
                message=f"The element's style is not allowed: {problems[0].message}",
                node=node,
            )
            return False
        selector = f"#{css_identifier(element_id)}"
        try:
            css = design_context.compile_rules(style, selector)
        except Exception as error:
            _emit(
                event_collector,
                severity=Severity.WARNING,
                code=EventCode.RENDER_STYLE_FAILED,
                message=f"The node's style could not be compiled: {error}",
                node=node,
                error=error,
            )
            return False
        rules = element_rules.get()
        if rules is None:
            # render_node called on its own: nowhere to write rules.
            return False
        rules[selector] = css
        return True

    def _compile_style(
        self,
        design_context: DesignContext,
        style: Style,
        event_collector: MCMSEventCollector | None,
        node: RenderNode | None,
    ) -> str:
        """Compile a node style; on failure drop it and record a warning."""
        try:
            return str(design_context.compile_style(style))
        except Exception as error:
            _emit(
                event_collector,
                severity=Severity.WARNING,
                code=EventCode.RENDER_STYLE_FAILED,
                message=f"The node's style could not be compiled: {error}",
                node=node,
                error=error,
            )
            return ""

    def _render_attribute(
        self,
        component_field: Field,
        name: str,
        value: Any,
        data_context: RuntimeDataContext | None = None,
        event_collector: MCMSEventCollector | None = None,
        node: RenderNode | None = None,
    ) -> str:
        """Render one ``name="value"`` attribute, or ``""`` to leave it out."""
        if value is None:
            return ""

        if isinstance(value, bool):
            return name if value else ""

        try:
            resolved_value = self.data_value_resolver.resolve(str(value), data_context)
            if is_unsafe_url(name, resolved_value):
                _emit(
                    event_collector,
                    severity=Severity.WARNING,
                    code=EventCode.RENDER_ATTRIBUTE_UNSAFE,
                    message=(
                        f"Attribute '{name}' was left out: its URL would run "
                        "code (javascript:, vbscript: or data:)."
                    ),
                    node=node,
                    field=name,
                )
                return ""
            render_value = component_field.to_js(resolved_value)
            if component_field.metadata.python_type is bool:
                return name if render_value else ""
            # Always quote, and escape exactly once: a value containing a
            # quote or "<" (typed by an editor or loaded from the database)
            # must stay inside its attribute. String fields already escape
            # in to_js(), so escaping again would show "&amp;quot;".
            text = str(render_value)
            if not isinstance(component_field, BaseStringField):
                text = escape(text, quote=True)
            return f'{name}="{text}"'
        except Exception as error:
            _emit(
                event_collector,
                severity=Severity.WARNING,
                code=EventCode.RENDER_ATTRIBUTE_UNRESOLVED,
                message=f"Attribute '{name}' could not be resolved: {error}",
                node=node,
                field=name,
                error=error,
            )
            # Leave the attribute out rather than writing error text into the
            # tag, which would produce broken HTML. The event records why.
            return ""

    def _render_content(
        self,
        component: Component,
        node: RenderNode,
        tree: RenderTree,
        design_context: DesignContext | None = None,
        data_context: RuntimeDataContext | None = None,
        event_collector: MCMSEventCollector | None = None,
    ) -> str:
        """Render the node's content field followed by its children."""
        main_value = ""
        if component.content_field is not None:
            value = node.values.get(component.content_field)

            if value is not None:
                try:
                    # Escapes the author's text and every data value, so data
                    # from the database is shown as text, never run as HTML.
                    main_value = self.data_value_resolver.resolve_text(
                        str(value), data_context, escape=escape
                    )
                except Exception as error:
                    _emit(
                        event_collector,
                        severity=Severity.WARNING,
                        code=EventCode.RENDER_CONTENT_UNRESOLVED,
                        message=f"The content could not be resolved: {error}",
                        node=node,
                        field=component.content_field,
                        error=error,
                    )
                    # Visitors see nothing rather than an error message.
                    main_value = ""

        return main_value + self._render_children(
            node, tree, design_context, data_context, event_collector=event_collector
        )

    def _render_children(
        self,
        node: RenderNode,
        tree: RenderTree,
        design_context: DesignContext | None = None,
        data_context: RuntimeDataContext | None = None,
        event_collector: MCMSEventCollector | None = None,
    ) -> str:
        """Render the node's children in order, each in its own boundary."""
        return "".join(
            self.render_node(
                child,
                tree,
                design_context,
                data_context,
                event_collector=event_collector,
            )
            for child in tree.get_children(node.id)
        )

    # ------------------------------------------------------------------
    # Failure reporting
    # ------------------------------------------------------------------

    @staticmethod
    def _classify_failure(error: Exception) -> EventCode:
        """Return the event code describing why a node failed."""
        if isinstance(error, InvalidComponentReferenceError):
            return EventCode.RENDER_COMPONENT_UNKNOWN
        if isinstance(error, RenderNodeValidationError):
            return EventCode.RENDER_NODE_INVALID
        return EventCode.RENDER_NODE_FAILED

    @classmethod
    def _failure_message(cls, node: RenderNode, error: Exception) -> str:
        """Return an editor-readable sentence about a failed node."""
        code = cls._classify_failure(error)
        if code is EventCode.RENDER_COMPONENT_UNKNOWN:
            return (
                f"Component '{node.component_id}' is not installed; "
                "this block was not rendered."
            )
        if code is EventCode.RENDER_NODE_INVALID:
            return f"'{node.component_id}' has invalid values: {error}"
        return f"'{node.component_id}' failed to render: {error}"
