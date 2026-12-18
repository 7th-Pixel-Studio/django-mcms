"""
Editor pages and the endpoints their JavaScript calls.

Pages (GET, HTML): :class:`PageEditorView`, :class:`LayoutEditorView`,
:class:`ThemeEditorView`. They render the canvas in
:attr:`~mcms.render.renderer.RenderMode.EDITOR` mode, so a broken component
shows as a placeholder the editor can select and fix, instead of breaking the
editor.

Endpoints (POST, JSON): :func:`perform_tree_operation` (pages),
:func:`perform_layout_operation` (layouts) and :func:`perform_theme_operation`
(themes). They follow the contract in :mod:`mcms.editor.endpoints`; tree
changes are validated on a copy before anything is saved
(:mod:`mcms.editor.operations`).
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any
from uuid import UUID

from django.apps import apps
from django.core.exceptions import PermissionDenied
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.views import View

from mcms.core.event_codes import EventCode
from mcms.core.event_collector import MCMSEventCollector
from mcms.core.events import Severity
from mcms.core.exceptions import MCMSError
from mcms.core.permissions import EditorRequiredMixin
from mcms.data.contexts.base import DataContextType
from mcms.design.theme import Theme
from mcms.editor.endpoints import (
    EditorRequest,
    EndpointError,
    editor_endpoint,
    may_see_tracebacks,
)
from mcms.editor.operations import (
    CREATING_OPERATIONS,
    apply_theme_operation,
    apply_validated_tree_operation,
    created_root,
    invalid,
    theme_section_name,
    tree_operation_name,
    tree_state,
)
from mcms.layouts.layout import MCMSLayout
from mcms.pages.enums import PageStatus
from mcms.pages.page import Page
from mcms.render.renderer import RenderMode
from mcms.render.tree import RenderTree
from mcms.runtime import MCMSRuntime, get_runtime
from mcms.sites.services import can_edit_site, editable_site_ids

# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------


def get_editor_plugins() -> list[str]:
    """Return the URLs of the editor scripts of the plugins that are on (and allowed)."""
    return get_runtime().plugin_manager.asset_urls("editor_js")


def get_editor_plugin_styles() -> list[str]:
    """Return the URLs of the editor styles of the plugins that are on (and allowed)."""
    return get_runtime().plugin_manager.asset_urls("editor_css")


class EditorTemplates:
    """
    The templates the editor offers: the built-in ones, then those of the
    plugins that are on (``<plugin>/<template>``).
    """

    def __init__(self, registry: Any, plugin_templates: dict[str, Any]) -> None:
        """Combine the template registry and the plugins' templates."""
        self.registry = registry
        self.plugin_templates = plugin_templates

    def get(self, name: str, /) -> Any:
        """Return a template by name; raise KeyError if there is none."""
        if name in self.plugin_templates:
            return self.plugin_templates[name]
        return self.registry.get(name)

    def choices(self) -> list[dict[str, str]]:
        """Return ``{"id", "name", "plugin"}`` for each template, for the editor."""
        choices = [
            {"id": key, "name": template.name, "plugin": ""}
            for key, template in self.registry.items()
        ]
        choices.extend(
            {"id": key, "name": template.name, "plugin": key.split("/", 1)[0]}
            for key, template in sorted(self.plugin_templates.items())
        )
        return choices


def _template_registry() -> EditorTemplates:
    """Return the templates the editor offers (built-in and from plugins)."""
    # Typed as Any: Django's AppConfig does not declare attributes set in ready().
    templates_app: Any = apps.get_app_config("mcms_templates")
    return EditorTemplates(
        templates_app.template_registry, get_runtime().plugin_manager.templates()
    )


def operation_url_prefix(name: str, kwarg: str, object_id: object) -> str:
    """
    Return the URL of an editor endpoint without its trailing ``<id>/``.

    The editor's JavaScript adds the id itself. Reversing the URL (instead of
    writing ``/admin/editor/…``) keeps the editor working wherever
    ``mcms.editor.urls`` is included.
    """
    url = reverse(f"mcms_editor:{name}", kwargs={kwarg: str(object_id)})
    return url.removesuffix(f"{object_id}/")


def _not_found(what: str) -> EndpointError:
    """Return a 404 ``editor.not_found`` error."""
    return EndpointError(404, EventCode.EDITOR_NOT_FOUND, f"{what} does not exist.")


def _check_site(user: Any, site_id: int | None) -> None:
    """Raise a 403 error unless ``user`` may edit content of ``site_id``."""
    if site_id is None or not can_edit_site(user, site_id):
        raise EndpointError(
            403, EventCode.EDITOR_FORBIDDEN, "You may not edit this site's content."
        )


def _load_page(runtime: MCMSRuntime, page_id: str) -> Page:
    """Return the page's latest version; raise 404 if there is none."""
    try:
        return runtime.page_repository.get_by_id(page_id=UUID(page_id), status=None)
    except (MCMSError, ValueError) as error:
        raise _not_found("This page") from error


def _load_layout(runtime: MCMSRuntime, layout_id: str) -> MCMSLayout:
    """Return the layout; raise 404 if there is none."""
    try:
        return runtime.layout_manager.layout_repository.get_by_id(
            layout_id=UUID(layout_id)
        )
    except (MCMSError, ValueError) as error:
        raise _not_found("This layout") from error


def _load_theme(runtime: MCMSRuntime, theme_id: str) -> UUID:
    """Return the theme's id after checking it exists; raise 404 otherwise."""
    try:
        theme_uuid = UUID(theme_id)
        runtime.theme_repository.get_by_id(theme_id=theme_uuid)
    except (MCMSError, ValueError) as error:
        raise _not_found("This theme") from error
    return theme_uuid


def tree_mappings(
    render_tree: RenderTree,
) -> tuple[dict[str, list[str]], dict[str, str]]:
    """Return the tree's child and parent mappings with string ids (for JSON)."""
    children_mapping = {
        str(parent): [str(child) for child in children]
        for parent, children in render_tree.children_mapping.items()
    }
    parent_mapping = {
        str(child): str(parent) for child, parent in render_tree.parent_mapping.items()
    }
    return children_mapping, parent_mapping


def render_canvas(
    runtime: MCMSRuntime,
    render_tree: RenderTree,
    events: MCMSEventCollector,
    *,
    site_id: int | None = None,
    theme: Theme | None = None,
) -> str:
    """Render a tree for the editor canvas (failed nodes become placeholders)."""
    return runtime.renderer.render(
        render_tree,
        runtime.design_context(theme, site_id=site_id),
        event_collector=events,
        mode=RenderMode.EDITOR,
    )


def serialize_editor_state(
    runtime: MCMSRuntime,
    render_tree: RenderTree,
    events: MCMSEventCollector,
    *,
    layout: str | None,
    published: bool,
    site_id: int | None,
    created_node: UUID | None = None,
) -> dict[str, Any]:
    """
    Return the state the page editor's JavaScript rebuilds itself from.

    ``tree`` is the whole tree in its stored form, which the editor keeps for
    undo and copy. ``created_node`` is the root of the subtree an operation
    added (``null`` otherwise), so the editor can select it.
    """
    children_mapping, parent_mapping = tree_mappings(render_tree)
    return {
        "tree": tree_state(render_tree),
        "created_node": str(created_node) if created_node else None,
        "nodes": render_tree.nodes.serialize(),
        "children_mapping": children_mapping,
        "parent_mapping": parent_mapping,
        "html": render_canvas(runtime, render_tree, events, site_id=site_id),
        "root_node": str(render_tree.root_id),
        "published": published,
        "selected_layout": layout,
    }


def serialize_theme_state(runtime: MCMSRuntime, theme: Theme) -> dict[str, Any]:
    """Return the state the theme editor's JavaScript rebuilds itself from."""
    design_context = runtime.design_manager.create_context(theme)
    return {
        "theme": runtime.design_manager.exporter.export_dict(theme),
        "css": design_context.compile(),
    }


def _succeeded(events: MCMSEventCollector, operation: str, message: str) -> None:
    """Record that an operation succeeded."""
    events.emit(
        severity=Severity.SUCCESS,
        code=EventCode.EDITOR_OPERATION_SUCCEEDED,
        message=message,
        operation=operation,
    )


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------


def _created(operation: str, before: RenderTree, after: RenderTree) -> UUID | None:
    """Return the root of the subtree a creating operation added, else ``None``."""
    if operation not in CREATING_OPERATIONS:
        return None
    return created_root(before, after)


@editor_endpoint("page.tree")
def perform_tree_operation(
    request: HttpRequest, call: EditorRequest, page_id: str
) -> Mapping[str, Any]:
    """
    Apply a tree operation to a page, save it, and return the new editor state.

    ``publish`` also publishes the saved version. The optional ``layout`` key
    sets the page's layout (``null`` for none); it must be a layout of the
    page's site.
    """
    runtime = get_runtime()
    page = _load_page(runtime, page_id)
    _check_site(request.user, page.site_id)

    operation = tree_operation_name(call.data)
    layout = page.layout
    if "layout" in call.data:
        layout = call.data["layout"] or None
        if layout is not None and runtime.get_layout(str(layout), page.site_id) is None:
            raise invalid(f"Layout {layout!r} does not exist on this site.")

    old_tree = page.render_tree
    new_tree = apply_validated_tree_operation(
        old_tree,
        operation,
        call.data,
        component_registry=runtime.component_registry,
        template_registry=_template_registry(),
    )

    # Only a valid result reaches this point: save it.
    page.render_tree = new_tree
    page.layout = layout
    runtime.page_repository.update_version(page)
    published = page.status is PageStatus.PUBLISHED
    if operation == "publish":
        page = runtime.page_repository.publish(page.id)
        published = True

    _succeeded(call.events, f"page.tree.{operation}", f"{operation} succeeded.")
    return serialize_editor_state(
        runtime,
        page.render_tree,
        call.events,
        layout=page.layout,
        published=published,
        site_id=page.site_id,
        created_node=_created(operation, old_tree, new_tree),
    )


@editor_endpoint("layout.tree")
def perform_layout_operation(
    request: HttpRequest, call: EditorRequest, layout_id: str
) -> Mapping[str, Any]:
    """Apply a tree operation to a layout, save it, and return the new state."""
    runtime = get_runtime()
    layout = _load_layout(runtime, layout_id)
    _check_site(request.user, layout.site_id)

    operation = tree_operation_name(call.data)
    old_tree = layout.render_tree
    layout.render_tree = apply_validated_tree_operation(
        old_tree,
        operation,
        call.data,
        component_registry=runtime.component_registry,
        template_registry=_template_registry(),
    )
    runtime.layout_manager.update(layout)

    _succeeded(call.events, f"layout.tree.{operation}", f"{operation} succeeded.")
    return serialize_editor_state(
        runtime,
        layout.render_tree,
        call.events,
        layout=None,
        published=True,
        site_id=layout.site_id,
        created_node=_created(operation, old_tree, layout.render_tree),
    )


@editor_endpoint("theme")
def perform_theme_operation(
    request: HttpRequest, call: EditorRequest, theme_id: str
) -> Mapping[str, Any]:
    """
    Apply a theme operation to the editor's working copy of a theme.

    The body carries the whole working copy (``theme``). Every section except
    ``save`` only previews: it returns the changed theme and its CSS. ``save``
    stores the working copy.
    """
    runtime = get_runtime()
    theme_uuid = _load_theme(runtime, theme_id)
    section = theme_section_name(call.data)

    importer = runtime.design_manager.importer
    theme_data = call.data.get("theme")
    if not isinstance(theme_data, Mapping):
        raise invalid("'theme' must be an object.")
    try:
        theme = importer.import_dict(dict(theme_data))
    except (MCMSError, ValueError, TypeError, KeyError) as error:
        raise invalid(f"The theme is not valid: {error}") from error

    apply_theme_operation(
        theme,
        section,
        call.data,
        importer=importer,
        save=lambda working: runtime.theme_repository.update_theme(theme_uuid, working),
    )

    _succeeded(call.events, f"theme.{section}", f"Theme {section} succeeded.")
    return serialize_theme_state(runtime, theme)


# ---------------------------------------------------------------------------
# Editor pages
# ---------------------------------------------------------------------------


class ThemeEditorView(EditorRequiredMixin, View):
    """The theme editor, previewing the theme on a real page."""

    template_name = "mcms_editor/theme_editor.html"

    def get(self, request: HttpRequest, theme_id: str) -> HttpResponse:
        """Show the theme editor."""
        runtime = get_runtime()
        try:
            theme = runtime.theme_repository.get_by_id(theme_id=UUID(theme_id))
        except (MCMSError, ValueError) as error:
            raise Http404("This theme does not exist.") from error

        events = MCMSEventCollector()
        preview_tree = theme_preview_tree(
            runtime, request.GET.get("page"), request.user
        )
        html = render_canvas(runtime, preview_tree, events, theme=theme)

        return render(
            request,
            self.template_name,
            {
                "title": theme.name,
                "html": html,
                "theme_css": runtime.design_context(theme).compile(),
                "theme_id": theme.id,
                "theme": runtime.design_manager.exporter.export_dict(theme),
                "theme_update_link": operation_url_prefix(
                    "theme-operation", "theme_id", theme.id
                ),
                "events": events.serialize(
                    include_traceback=may_see_tracebacks(request)
                ),
            },
        )


class PageEditorView(EditorRequiredMixin, View):
    """The page editor."""

    template_name = "mcms_editor/page_editor.html"

    def get(self, request: HttpRequest, page_id: str) -> HttpResponse:
        """Show the page editor; opening a published page starts a draft."""
        runtime = get_runtime()
        try:
            page = runtime.page_repository.get_by_id(page_id=UUID(page_id), status=None)
        except (MCMSError, ValueError) as error:
            raise Http404("This page does not exist.") from error
        if page.site_id is None or not can_edit_site(request.user, page.site_id):
            raise PermissionDenied("You may not edit this site's pages.")

        is_published = page.status == PageStatus.PUBLISHED
        if is_published:
            page.status = PageStatus.DRAFT
            runtime.page_repository.save_version(page)

        events = MCMSEventCollector()
        context = editor_page_context(runtime, page.render_tree, events, page.site_id)
        return render(
            request,
            self.template_name,
            {
                **context,
                "page": page,
                "page_id": page.id,
                "return_page": "Pages",
                "return_url": "admin:mcms_pages_pagemodel_changelist",
                "title": page.title,
                "tree_operation_url": operation_url_prefix(
                    "tree-operation", "page_id", page.id
                ),
                "published": is_published,
                "events": events.serialize(
                    include_traceback=may_see_tracebacks(request)
                ),
                "layout_options": [
                    identifier
                    for identifier, _name in runtime.layout_options(page.site_id)
                ],
                "selected_layout": page.layout,
            },
        )


class LayoutEditorView(EditorRequiredMixin, View):
    """The layout editor (the page editor, pointed at a layout)."""

    template_name = "mcms_editor/page_editor.html"

    def get(self, request: HttpRequest, layout_id: str) -> HttpResponse:
        """Show the layout editor."""
        runtime = get_runtime()
        try:
            layout = runtime.layout_manager.layout_repository.get_by_id(
                layout_id=UUID(layout_id)
            )
        except (MCMSError, ValueError) as error:
            raise Http404("This layout does not exist.") from error
        if layout.site_id is None or not can_edit_site(request.user, layout.site_id):
            raise PermissionDenied("You may not edit this site's layouts.")

        events = MCMSEventCollector()
        context = editor_page_context(
            runtime, layout.render_tree, events, layout.site_id
        )
        return render(
            request,
            self.template_name,
            {
                **context,
                "page": layout,
                # Operations address the layout by id: identifiers are only
                # unique within a site.
                "page_id": str(layout.id),
                "return_page": "Layouts",
                "title": layout.name,
                "tree_operation_url": operation_url_prefix(
                    "layout-operation", "layout_id", layout.id
                ),
                "published": True,
                "events": events.serialize(
                    include_traceback=may_see_tracebacks(request)
                ),
                "layout_options": [],
                "selected_layout": None,
            },
        )


def editor_page_context(
    runtime: MCMSRuntime,
    render_tree: RenderTree,
    events: MCMSEventCollector,
    site_id: int | None = None,
) -> dict[str, Any]:
    """Return the template context shared by the page and layout editors."""
    children_mapping, parent_mapping = tree_mappings(render_tree)
    templates = _template_registry()
    return {
        "html": render_canvas(runtime, render_tree, events, site_id=site_id),
        "nodes": render_tree.nodes.serialize(),
        "tree": tree_state(render_tree),
        "components": runtime.component_registry.serialize(),
        "theme_css": runtime.design_context(site_id=site_id).compile(),
        "children_mapping": children_mapping,
        "parent_mapping": parent_mapping,
        "root_node": str(render_tree.root_id),
        # Only the fields each source allows: the editor offers nothing a
        # page could not read.
        "data_mapping": runtime.data_registry.describe(),
        "templates": templates.choices(),
        "editor_plugins": get_editor_plugins(),
        "editor_plugin_styles": get_editor_plugin_styles(),
        "data_context_types": [
            ["None", "None"],
            *[[context, context] for context in DataContextType],
        ],
    }


def theme_preview_tree(
    runtime: MCMSRuntime, page_id: str | None, user: Any
) -> RenderTree:
    """
    Return the tree the theme editor previews the theme on.

    Uses the page given by ``?page=<id>`` when there is one, otherwise the most
    recently created page, otherwise an empty tree. Only pages of sites the
    user may edit are used. The page's latest version is used, published or
    not, so the preview works before anything is live.
    """
    from mcms.pages.models.pages import PageModel

    pages = PageModel.objects.order_by("-pk")
    site_ids = editable_site_ids(user)
    if site_ids is not None:
        pages = pages.filter(site_id__in=site_ids)
    if page_id is not None:
        try:
            pages = pages.filter(pk=UUID(page_id))
        except ValueError:
            return RenderTree()  # not a page id: preview on an empty tree
    chosen = pages.first()
    if chosen is None:
        return RenderTree()
    page = runtime.page_repository.get_by_id(page_id=chosen.pk, status=None)
    return runtime.page_tree(page)
