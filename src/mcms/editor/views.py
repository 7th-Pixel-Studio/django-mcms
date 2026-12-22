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

from mcms.components.components.structure.shared_section import (
    SHARED_SECTION_COMPONENT,
)
from mcms.components.global_fields import MOTION_TRIGGER_LABELS
from mcms.core.access import AUDIENCE_LABELS, EVERYTHING, OPERATOR_LABELS
from mcms.core.event_codes import EventCode
from mcms.core.event_collector import MCMSEventCollector
from mcms.core.events import Severity
from mcms.core.exceptions import MCMSError
from mcms.core.permissions import EditorRequiredMixin
from mcms.data.contexts.base import DataContextType
from mcms.design.checker import STATES, Problem, check_theme
from mcms.design.checker import errors as checker_errors
from mcms.design.motion import MOTION_TRIGGERS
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
from mcms.editor.theme_sample import theme_sample_tree
from mcms.layouts.exceptions import LayoutManagerError
from mcms.layouts.layout import MCMSLayout, content_missing_error
from mcms.pages.enums import PageStatus
from mcms.pages.page import Page
from mcms.render.renderer import RenderMode
from mcms.render.tree import RenderTree
from mcms.runtime import MCMSRuntime, get_runtime
from mcms.sections.repository import SectionRepository
from mcms.sections.section import SharedSection
from mcms.sites.services import can_edit_site, editable_site_ids
from mcms.templates.enums import TemplateKind
from mcms.templates.providers import ProvidedTemplate, provided_templates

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
    The templates the editor offers: the built-in ones, those of the plugins
    that are on (``<plugin>/<template>``), and those provided for the site,
    such as its theme's (``theme:<theme>/<template>``).
    """

    def __init__(
        self,
        registry: Any,
        plugin_templates: dict[str, Any],
        *,
        for_layout: bool = False,
        provided: dict[str, ProvidedTemplate] | None = None,
    ) -> None:
        """
        Combine the template registry, the plugins' and the provided templates.

        Templates of kind ``layout`` (the page content node) are offered only
        with ``for_layout``: they mean nothing on a page.
        """
        self.registry = registry
        self.plugin_templates = plugin_templates
        self.provided = provided or {}
        self.for_layout = for_layout

    def _offered(self, template: Any) -> bool:
        return self.for_layout or getattr(template, "kind", None) != TemplateKind.LAYOUT

    def get(self, name: str, /) -> Any:
        """Return a template by name; raise KeyError if there is none here."""
        if name in self.plugin_templates:
            template = self.plugin_templates[name]
        elif name in self.provided:
            template = self.provided[name].definition
        else:
            template = self.registry.get(name)
        if not self._offered(template):
            raise KeyError(name)
        return template

    def choices(self) -> list[dict[str, str]]:
        """
        Return ``{"id", "name", "plugin", "source"}`` for each template, for
        the editor (``source`` names a provided template's origin).
        """
        choices = [
            {"id": key, "name": template.name, "plugin": "", "source": ""}
            for key, template in self.registry.items()
            if self._offered(template)
        ]
        choices.extend(
            {
                "id": key,
                "name": template.name,
                "plugin": key.split("/", 1)[0],
                "source": "",
            }
            for key, template in sorted(self.plugin_templates.items())
            if self._offered(template)
        )
        choices.extend(
            {
                "id": key,
                "name": item.definition.name,
                "plugin": "",
                "source": item.source,
            }
            for key, item in sorted(self.provided.items())
            if self._offered(item.definition)
        )
        return choices


def _template_registry(
    *, for_layout: bool = False, site_id: int | None = None
) -> EditorTemplates:
    """
    Return the templates the editor offers: built-in, from plugins, and
    those provided for ``site_id`` (its theme's).
    """
    # Typed as Any: Django's AppConfig does not declare attributes set in ready().
    templates_app: Any = apps.get_app_config("mcms_templates")
    return EditorTemplates(
        templates_app.template_registry,
        get_runtime().plugin_manager.templates(),
        for_layout=for_layout,
        provided=provided_templates(site_id),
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


def _load_section(repository: SectionRepository, section_id: str) -> SharedSection:
    """Return the shared section; raise 404 if there is none."""
    try:
        return repository.get_by_id(UUID(section_id))
    except (MCMSError, ValueError) as error:
        raise _not_found("This shared section") from error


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
    layout: str | None = None,
) -> str:
    """
    Render a tree for the editor canvas (failed nodes become placeholders).

    With ``layout`` (a page's layout identifier), the page is shown inside the
    layout, as visitors see it (C56). The layout's own elements are not in the
    page's nodes, so the canvas does not let them be selected; they are edited
    in the layout editor. A layout that is missing or has no content node is
    reported as a warning, and the page is shown alone.
    """
    tree = render_tree
    if layout:
        found = runtime.get_layout(layout, site_id)
        if found is None:
            events.emit(
                severity=Severity.WARNING,
                code=EventCode.EDITOR_LAYOUT_UNUSABLE,
                message=f"The layout {layout!r} does not exist on this site.",
                operation="editor.canvas",
            )
        else:
            try:
                tree = runtime.layout_manager.join_layout_to_content(found, render_tree)
            except LayoutManagerError as error:
                events.emit(
                    severity=Severity.WARNING,
                    code=EventCode.EDITOR_LAYOUT_UNUSABLE,
                    message=str(error),
                    operation="editor.canvas",
                )
    return runtime.renderer.render(
        tree,
        runtime.design_context(theme, site_id=site_id),
        event_collector=events,
        mode=RenderMode.EDITOR,
        # Every element, whatever its access rule: the editor marks them, and
        # "Preview as" hides them in the browser.
        viewer=EVERYTHING,
        # Shared sections as visitors see them: their published version.
        sections=runtime.sections_for(site_id),
        menus=runtime.menus_for(site_id),
        plugin_settings=runtime.plugin_settings_for(site_id),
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
        "html": render_canvas(
            runtime, render_tree, events, site_id=site_id, layout=layout
        ),
        "root_node": str(render_tree.root_id),
        "published": published,
        "selected_layout": layout,
    }


def theme_errors(theme_data: Mapping[str, Any]) -> list[Problem]:
    """Return the errors (not warnings) the theme checker finds in ``theme_data``."""
    return checker_errors(check_theme(theme_data))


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
    sections = runtime.sections_for(page.site_id)
    new_tree = apply_validated_tree_operation(
        old_tree,
        operation,
        call.data,
        component_registry=runtime.component_registry,
        template_registry=_template_registry(site_id=page.site_id),
        sections=sections,
    )

    # Only a valid result reaches this point: save it.
    page.render_tree = new_tree
    page.layout = layout
    runtime.page_repository.update_version(page)
    if operation == "publish":
        page = runtime.page_repository.publish(page.id, sections=sections)
    # The Publish button shows only when there is something to publish.
    published = not runtime.page_repository.has_unpublished_changes(page.id)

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
    new_tree = apply_validated_tree_operation(
        old_tree,
        operation,
        call.data,
        component_registry=runtime.component_registry,
        template_registry=_template_registry(for_layout=True, site_id=layout.site_id),
        sections=runtime.sections_for(layout.site_id),
    )
    if MCMSLayout.get_content_node(new_tree) is None:
        # Pages could not be shown inside it: refused, nothing is saved.
        raise invalid(str(content_missing_error(layout.identifier)))
    layout.render_tree = new_tree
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


@editor_endpoint("section.tree")
def perform_section_operation(
    request: HttpRequest, call: EditorRequest, section_id: str
) -> Mapping[str, Any]:
    """
    Apply a tree operation to a shared section's draft, save it, and return
    the new state. ``publish`` also makes the draft what pages show.

    A section cannot hold another shared section: such a change is refused.
    """
    runtime = get_runtime()
    repository = SectionRepository()
    section = _load_section(repository, section_id)
    _check_site(request.user, section.site_id)

    operation = tree_operation_name(call.data)
    if operation == "detach_section":
        raise invalid("A shared section holds no shared sections to copy.")
    old_tree = section.draft_tree
    new_tree = apply_validated_tree_operation(
        old_tree,
        operation,
        call.data,
        component_registry=runtime.component_registry,
        template_registry=_template_registry(site_id=section.site_id),
    )
    if any(
        new_tree.get_node(node_id).component_id == SHARED_SECTION_COMPONENT
        for node_id in new_tree.subtree_ids(new_tree.root_id)
    ):
        raise invalid("A shared section cannot hold another shared section.")

    section.draft_tree = new_tree
    repository.save_draft(section)
    if operation == "publish":
        section = repository.publish(section.id)
    published = not repository.has_unpublished_changes(repository.get_by_id(section.id))

    _succeeded(call.events, f"section.tree.{operation}", f"{operation} succeeded.")
    return serialize_editor_state(
        runtime,
        new_tree,
        call.events,
        layout=None,
        published=published,
        site_id=section.site_id,
        created_node=_created(operation, old_tree, new_tree),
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
    if section not in ("save", "preview"):
        # The answer becomes the editor's working copy, sent back with every
        # later request: a change that makes the theme invalid (a token that
        # does not exist, a forbidden value) is refused here, so one mistake
        # cannot make every following request fail (C75).
        problems = theme_errors(runtime.design_manager.exporter.export_dict(theme))
        if problems:
            raise invalid(
                "Not applied: "
                + "; ".join(
                    f"{problem.path}: {problem.message}" for problem in problems
                )
            )

    _succeeded(call.events, f"theme.{section}", f"Theme {section} succeeded.")
    state = serialize_theme_state(runtime, theme)
    preview_page = call.data.get("page")
    if section == "preview" and isinstance(preview_page, str):
        # Another preview page was chosen: its rendering, in the working copy.
        state["html"] = render_canvas(
            runtime,
            theme_preview_tree(runtime, preview_page, request.user, theme),
            call.events,
            theme=theme,
        )
    return state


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
        preview_page = request.GET.get("page") or SAMPLE_PAGE
        preview_tree = theme_preview_tree(runtime, preview_page, request.user, theme)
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
                "preview_pages": theme_preview_pages(request.user),
                "preview_page": preview_page,
                "style_states": list(STATES),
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

        if page.status == PageStatus.PUBLISHED:
            page.status = PageStatus.DRAFT
            runtime.page_repository.save_version(page)
        # Publish shows only when the draft differs from the published page.
        is_published = not runtime.page_repository.has_unpublished_changes(page.id)

        events = MCMSEventCollector()
        context = editor_page_context(
            runtime, page.render_tree, events, page.site_id, layout=page.layout
        )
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
        if layout.content_node is None:
            # A layout stored before content nodes were required.
            events.emit(
                severity=Severity.WARNING,
                code=EventCode.EDITOR_LAYOUT_UNUSABLE,
                message=str(content_missing_error(layout.identifier)),
                operation="editor.layout",
            )
        context = editor_page_context(
            runtime, layout.render_tree, events, layout.site_id, for_layout=True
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
                # Layouts have no layout and no drafts: no Select Layout, no
                # Publish (each change is live once saved).
                "is_layout_editor": True,
            },
        )


class SectionEditorView(EditorRequiredMixin, View):
    """The shared section editor (the page editor, pointed at a section)."""

    template_name = "mcms_editor/page_editor.html"

    def get(self, request: HttpRequest, section_id: str) -> HttpResponse:
        """Show the section editor, on the section's draft."""
        runtime = get_runtime()
        repository = SectionRepository()
        try:
            section = repository.get_by_id(UUID(section_id))
        except (MCMSError, ValueError) as error:
            raise Http404("This shared section does not exist.") from error
        if not can_edit_site(request.user, section.site_id):
            raise PermissionDenied("You may not edit this site's shared sections.")

        events = MCMSEventCollector()
        context = editor_page_context(
            runtime, section.draft_tree, events, section.site_id, for_section=True
        )
        return render(
            request,
            self.template_name,
            {
                **context,
                "page": section,
                "page_id": str(section.id),
                "return_page": "Shared sections",
                "title": section.name,
                "tree_operation_url": operation_url_prefix(
                    "section-operation", "section_id", section.id
                ),
                "published": not repository.has_unpublished_changes(section),
                "events": events.serialize(
                    include_traceback=may_see_tracebacks(request)
                ),
                "layout_options": [],
                "selected_layout": None,
                # Drafts and Publish, like a page; no layout.
                "is_section_editor": True,
            },
        )


def site_sections(site_id: int | None) -> list[dict[str, Any]]:
    """
    Return the site's shared sections for the editor: identifier, name,
    whether pages show it yet, and the URL of its editor.
    """
    if site_id is None:
        return []
    return [
        {
            "identifier": section.identifier,
            "name": section.name,
            "published": section.published_tree is not None,
            "edit_url": reverse(
                "mcms_editor:section_edit", kwargs={"section_id": str(section.id)}
            ),
        }
        for section in SectionRepository().all(site_id)
    ]


def site_menus(site_id: int | None) -> list[dict[str, Any]]:
    """Return the site's menus for the editor: identifier, name, admin URL."""
    if site_id is None:
        return []
    from mcms.menus.models.menu import MenuModel

    return [
        {
            "identifier": menu.identifier,
            "name": menu.name,
            "edit_url": reverse("admin:mcms_menus_menumodel_change", args=[menu.pk]),
        }
        for menu in MenuModel.objects.filter(site_id=site_id)
    ]


def editor_page_context(
    runtime: MCMSRuntime,
    render_tree: RenderTree,
    events: MCMSEventCollector,
    site_id: int | None = None,
    *,
    layout: str | None = None,
    for_layout: bool = False,
    for_section: bool = False,
) -> dict[str, Any]:
    """
    Return the template context shared by the page, layout and section editors.

    ``for_layout``: the layout editor (it also offers layout templates).
    ``for_section``: the section editor (it offers no shared sections: a
    section cannot hold another).
    """
    children_mapping, parent_mapping = tree_mappings(render_tree)
    templates = _template_registry(for_layout=for_layout, site_id=site_id)
    design_context = runtime.design_context(site_id=site_id)
    return {
        "html": render_canvas(
            runtime, render_tree, events, site_id=site_id, layout=layout
        ),
        "nodes": render_tree.nodes.serialize(),
        "tree": tree_state(render_tree),
        # The section editor does not offer the Shared section element.
        "components": {
            identifier: component
            for identifier, component in runtime.component_registry.serialize().items()
            if not (for_section and identifier == SHARED_SECTION_COMPONENT)
        },
        "theme_css": design_context.compile(),
        # The theme's breakpoints, smallest first, for an element's
        # responsive styles in the style editor.
        "breakpoints": [
            {"identifier": identifier, "query": breakpoint.query}
            for identifier, breakpoint in design_context.theme.breakpoints.items()
        ],
        # The states an element's style may have (mcms.design.checker).
        "style_states": list(STATES),
        # What an element's Animation and Effects sections offer: the site
        # theme's animations and effects, and when an animation plays.
        "motion": {
            "animations": sorted(design_context.theme.animations),
            "effects": sorted(design_context.theme.effects),
            "triggers": [
                [trigger, MOTION_TRIGGER_LABELS[trigger]] for trigger in MOTION_TRIGGERS
            ],
        },
        "children_mapping": children_mapping,
        "parent_mapping": parent_mapping,
        "root_node": str(render_tree.root_id),
        # An element's Access section, and "Preview as": who may see what.
        "access": {
            "audiences": [[str(key), label] for key, label in AUDIENCE_LABELS.items()],
            "operators": [[str(key), label] for key, label in OPERATOR_LABELS.items()],
            "groups": _group_names(),
        },
        # Only the fields each source allows: the editor offers nothing a
        # page could not read.
        "data_mapping": runtime.data_registry.describe(),
        "templates": templates.choices(),
        # The site's shared sections, for the Shared section element.
        "sections": [] if for_section else site_sections(site_id),
        # The site's menus, for the Menu element.
        "menus": site_menus(site_id),
        "editor_plugins": get_editor_plugins(),
        "editor_plugin_styles": get_editor_plugin_styles(),
        "data_context_types": [
            ["None", "None"],
            *[[context, context] for context in DataContextType],
        ],
    }


def _group_names() -> list[str]:
    """The names of the Django groups (offered in Access and Preview as)."""
    from django.contrib.auth.models import Group

    return list(Group.objects.order_by("name").values_list("name", flat=True))


#: The value of ``?page=`` (and of the preview list) for the sample page.
SAMPLE_PAGE = "sample"


def theme_preview_pages(user: Any) -> list[dict[str, str]]:
    """
    Return the pages the theme editor can preview on, for its page list.

    The pages of the sites the user may edit (``{"id", "label"}``), by site
    and path; the sample page (every component) comes first in the editor.
    """
    from mcms.pages.models.pages import PageModel

    pages = PageModel.objects.select_related("site").order_by("site__domain", "path")
    site_ids = editable_site_ids(user)
    if site_ids is not None:
        pages = pages.filter(site_id__in=site_ids)
    several_sites = site_ids is None or len(site_ids) > 1
    return [
        {
            "id": str(page.pk),
            "label": f"{page.title} ({page.path})"
            + (f" — {page.site.domain}" if several_sites else ""),
        }
        for page in pages
    ]


def theme_preview_tree(
    runtime: MCMSRuntime, page_id: str | None, user: Any, theme: Theme | None = None
) -> RenderTree:
    """
    Return the tree the theme editor previews the theme on.

    Without ``page_id`` (or with ``"sample"``), the sample page: every
    component in every variant, without a layout
    (:mod:`mcms.editor.theme_sample`). Otherwise that page, inside its layout,
    if it belongs to a site the user may edit; its latest version is used,
    published or not, so the preview works before anything is live. A page
    that cannot be used gives the sample page. The sample page shows
    ``theme``'s animations and effects too.
    """
    from mcms.pages.models.pages import PageModel

    if page_id and page_id != SAMPLE_PAGE:
        pages = PageModel.objects.all()
        site_ids = editable_site_ids(user)
        if site_ids is not None:
            pages = pages.filter(site_id__in=site_ids)
        try:
            chosen = pages.filter(pk=UUID(page_id)).first()
        except ValueError:
            chosen = None
        if chosen is not None:
            page = runtime.page_repository.get_by_id(page_id=chosen.pk, status=None)
            return runtime.page_tree(page)
    return theme_sample_tree(
        runtime.component_registry.items(),
        animations=list(theme.animations) if theme is not None else (),
        effects=list(theme.effects) if theme is not None else (),
    )
