"""
The MCMS runtime: the object that wires the sub-packages together.

The runtime holds the shared services (component registry, data registry,
renderer, design manager, repositories, plugin manager) and turns a page into
a complete HTML response. Use :func:`get_runtime` to obtain it.

Creating the runtime has no side effects: it reads nothing from the database
and writes no files. Data is read when a page is rendered, and plugin assets
are prepared the first time they are needed.
"""

from __future__ import annotations

import functools
import threading
from collections.abc import Mapping
from html import escape
from pathlib import Path
from typing import Any

from django.apps import apps
from django.conf import settings
from django.http import (
    Http404,
    HttpRequest,
    HttpResponse,
    HttpResponsePermanentRedirect,
    HttpResponseRedirect,
)
from django.middleware.csrf import get_token
from django.template.loader import render_to_string
from django.utils.safestring import mark_safe

from mcms.components.registry import ComponentRegistry
from mcms.core.event_codes import EventCode
from mcms.core.event_collector import MCMSEventCollector
from mcms.core.events import Severity, format_exception_traceback
from mcms.core.settings import mcms_settings
from mcms.data.contexts.executor import DataContextExecutor
from mcms.data.exceptions import DataNotFoundError
from mcms.data.registry import DataRegistry
from mcms.design.context import DesignContext
from mcms.design.exceptions import ThemeRepositoryError
from mcms.design.manager import DesignManager
from mcms.design.repository import ThemeRepository
from mcms.design.theme import Theme
from mcms.layouts.layout import MCMSLayout
from mcms.layouts.manager import LayoutManager
from mcms.pages.page import Page
from mcms.pages.repository import PageRepository
from mcms.pages.routing import PageMatch, RedirectMatch, find_page
from mcms.plugins.manager import PluginManager
from mcms.render.exceptions import RenderTreeValidationError
from mcms.render.renderer import Renderer, RenderMode
from mcms.render.serialization import RenderTreeSerializer
from mcms.render.tree import RenderTree
from mcms.sites.services import current_site, theme_identifier_for_site

#: The theme used when no theme in the database is marked active.
DEFAULT_THEME_PATH: Path = (
    Path(__file__).resolve().parent / "design" / "themes" / "default-theme.json"
)


class MCMSRuntime:
    """
    Shared services for rendering and editing MCMS content.

    Parameters
    ----------
    component_registry:
        All registered components.
    data_registry:
        Data sources that pages can bind to.
    data_context_executor:
        Runs data contexts while rendering.
    design_manager:
        Imports, exports and compiles themes.
    page_repository:
        Reads and writes pages.
    plugin_manager:
        Installed plugins and their assets.
    layout_manager:
        Reads and writes layouts.
    """

    def __init__(
        self,
        *,
        component_registry: ComponentRegistry,
        data_registry: DataRegistry,
        data_context_executor: DataContextExecutor,
        design_manager: DesignManager,
        page_repository: PageRepository,
        plugin_manager: PluginManager,
        layout_manager: LayoutManager,
    ) -> None:
        self.component_registry = component_registry
        self.data_registry = data_registry
        self.data_context_executor = data_context_executor
        self.design_manager = design_manager
        self.page_repository = page_repository
        self.plugin_manager = plugin_manager
        self.layout_manager = layout_manager

        self.renderer = Renderer(component_registry, data_context_executor)
        self.serializer = RenderTreeSerializer()
        self.theme_repository = ThemeRepository(
            design_manager.importer, design_manager.exporter
        )

        # An Event, not a bool: the second check inside the lock (another thread
        # may have finished while this one waited) must not be narrowed away.
        self._plugins_ready = threading.Event()
        self._plugins_lock = threading.Lock()

    # --- Themes -----------------------------------------------------------

    @functools.cached_property
    def default_theme(self) -> Theme:
        """The theme bundled with MCMS, used when no theme is active."""
        return self.design_manager.importer.import_file(DEFAULT_THEME_PATH)

    def active_theme(self, site_id: int | None = None) -> Theme:
        """
        Return the theme to use, most specific first.

        1. The theme chosen for the site in its MCMS settings, if any.
        2. The theme marked active for the whole installation.
        3. The theme bundled with MCMS, so a fresh installation renders without
           any set-up and without the runtime writing to the database.
        """
        if site_id is not None:
            identifier = theme_identifier_for_site(site_id)
            if identifier is not None:
                try:
                    return self.theme_repository.get(identifier=identifier)
                except ThemeRepositoryError:
                    pass  # the chosen theme was deleted; fall back below
        try:
            return self.theme_repository.get_active()
        except ThemeRepositoryError:
            return self.default_theme

    def design_context(
        self, theme: Theme | None = None, site_id: int | None = None
    ) -> DesignContext:
        """
        Return a design context for ``theme``, or for the site's theme.

        A new context is created on every call, so a theme edited in the
        editor is used straight away.
        """
        return self.design_manager.create_context(theme or self.active_theme(site_id))

    # --- Layouts ----------------------------------------------------------

    def get_layout(
        self, identifier: str, site_id: int | None = None
    ) -> MCMSLayout | None:
        """
        Return a site's layout with ``identifier``, read from the database.

        Layouts are read on every call rather than cached in memory, so with
        several server processes a layout edited in one is seen by all.
        """
        return self.layout_manager.layout_repository.get(identifier, site_id)

    def layout_options(self, site_id: int | None = None) -> list[tuple[str, str]]:
        """Return ``(identifier, name)`` for a site's layouts, for the editor."""
        return [
            (layout.identifier, layout.name)
            for layout in self.layout_manager.layout_repository.get_all(site_id)
        ]

    def page_tree(self, page: Page) -> RenderTree:
        """
        Return the tree to render for ``page``: its content inside its layout.

        A page without a layout, or whose layout no longer exists, is rendered
        on its own.
        """
        if not page.layout:
            return page.render_tree
        layout = self.get_layout(page.layout, page.site_id)
        if layout is None:
            return page.render_tree
        return self.layout_manager.join_layout_to_content(layout, page.render_tree)

    # --- Plugins ----------------------------------------------------------

    def ensure_plugin_assets(self) -> None:
        """
        Copy bundled plugin assets into the static folders, once per process.

        Done on first use rather than at start-up so that starting Django (for
        example to run ``migrate``) never writes files. Milestone M6 moves
        plugin files out of the package folders.
        """
        if self._plugins_ready.is_set():
            return
        with self._plugins_lock:
            if self._plugins_ready.is_set():
                return
            self.plugin_manager.init_resolver(
                Path(apps.get_app_config("mcms").path) / "static" / "plugins",
                Path(apps.get_app_config("mcms_editor").path) / "static" / "plugins",
            )
            self.plugin_manager.init_default_plugins()
            self._plugins_ready.set()

    def plugin_script_tags(self) -> str:
        """Return ``<script>`` tags for the public JavaScript of every plugin."""
        self.ensure_plugin_assets()
        files = self.plugin_manager.load_js_file_list(
            is_editor=False,
            is_static=True,
            is_relative=True,
            relative_to=Path(apps.get_app_config("mcms").path) / "static",
        )
        return "\n".join(
            f'<script src="{escape(file, quote=True)}" defer></script>'
            for file in files
        )

    # --- Pages ------------------------------------------------------------

    def page_document(
        self, request: HttpRequest, page: Page, body: str, css: str
    ) -> str:
        """
        Return the complete HTML document for a rendered page.

        Uses the template ``mcms/page.html`` (override it in your project's
        templates). The title is the ``MCMS_PAGE_TITLE`` setting (default
        ``"{title} | {site}"``) filled with the page title and site name.
        """
        site = current_site(request)
        title_format = str(mcms_settings.PAGE_TITLE)
        title = (
            title_format.format(title=page.title, site=site.name)
            if site.name
            else page.title
        )
        context = {
            "language": page.language or settings.LANGUAGE_CODE,
            "title": title,
            "description": page.description,
            "noindex": page.noindex,
            "canonical_url": request.build_absolute_uri(request.path),
            # Theme CSS comes from the admin; "</" could end the <style> element.
            "css": mark_safe(css.replace("</", "<\\/")),
            "body": mark_safe(body),  # escaped by the renderer
            "scripts": mark_safe(self.plugin_script_tags()),
            "page": page,
            "site": site,
        }
        return render_to_string("mcms/page.html", context, request=request)

    def render_page(
        self,
        request: HttpRequest,
        page: Page,
        event_collector: MCMSEventCollector | None = None,
        mode: RenderMode = RenderMode.PUBLIC,
        url_parameters: Mapping[str, str] | None = None,
    ) -> str:
        """
        Render ``page`` for ``request`` as a complete HTML document.

        Parameters
        ----------
        request:
            The current request; used for data binding and the CSRF token.
        page:
            The page to render.
        event_collector:
            Collects problems found while rendering. A new one is used when
            omitted, so events never mix between requests.
        mode:
            What to show in place of a component that fails to render.
        url_parameters:
            Values of the page path's parameters (``--url.<name>--``).

        Raises
        ------
        RenderTreeValidationError
            If the page's tree is structurally broken.
        DataNotFoundError
            If a required data context found nothing (answer 404).
        """
        design_context = self.design_context(site_id=page.site_id)
        body = self.renderer.render(
            self.page_tree(page),
            design_context,
            request,
            event_collector=event_collector or MCMSEventCollector(),
            csrf_context={"csrf_token": get_token(request)},
            mode=mode,
            url_parameters=url_parameters,
        )
        return self.page_document(request, page, body, design_context.compile())

    def find(self, request: HttpRequest) -> PageMatch | RedirectMatch:
        """
        Return the page (or redirect) for ``request.path`` on the request's site.

        Raises
        ------
        Http404
            If no site matches the request, or nothing serves this path.
        """
        site = current_site(request)
        found = find_page(request.path, site.id)
        if found is None:
            raise Http404(f"No published page at {request.path}")
        return found

    def generate_page_html(self, request: HttpRequest) -> str:
        """
        Render the published page at ``request.path`` as an HTML document.

        Raises
        ------
        Http404
            If nothing is published at this path (redirects count as nothing
            here; :meth:`page_response` follows them), or a required data
            context found nothing.
        """
        found = self.find(request)
        if not isinstance(found, PageMatch):
            raise Http404(f"{request.path} is a redirect")
        try:
            return self.render_page(
                request, found.page, url_parameters=found.parameters
            )
        except DataNotFoundError as error:
            raise Http404(str(error)) from error

    def page_response(
        self,
        request: HttpRequest,
        event_collector: MCMSEventCollector | None = None,
    ) -> HttpResponse:
        """
        Return the response for ``request.path``: a page, a redirect, or 404.

        A path without its trailing slash is redirected to the path with it
        when that has a page. A component that fails is left out of the page
        (see :class:`~mcms.render.renderer.RenderMode`). If the page cannot be
        rendered at all, the error is logged with an error id and visitors get
        a short 500 page quoting that id; with ``DEBUG`` on the exception is
        raised instead, so Django's debug page shows it.

        Raises
        ------
        Http404
            If nothing serves this path.
        """
        events = (
            event_collector if event_collector is not None else MCMSEventCollector()
        )
        try:
            found = self.find(request)
        except Http404:
            if not request.path.endswith("/"):
                site = current_site(request)
                if find_page(request.path + "/", site.id) is not None:
                    query = request.META.get("QUERY_STRING", "")
                    target = request.path + "/" + (f"?{query}" if query else "")
                    return HttpResponsePermanentRedirect(target)
            raise
        if isinstance(found, RedirectMatch):
            if found.permanent:
                return HttpResponsePermanentRedirect(found.location)
            return HttpResponseRedirect(found.location)
        try:
            return HttpResponse(
                self.render_page(
                    request,
                    found.page,
                    event_collector=events,
                    url_parameters=found.parameters,
                )
            )
        except DataNotFoundError as error:
            raise Http404(str(error)) from error
        except Exception as error:
            if settings.DEBUG:
                raise
            code = (
                EventCode.RENDER_TREE_INVALID
                if isinstance(error, RenderTreeValidationError)
                else EventCode.RENDER_NODE_FAILED
            )
            event = events.emit(
                severity=Severity.FATAL,
                code=code,
                message=f"The page at {request.path} could not be rendered: {error}",
                operation="render.page",
                traceback=format_exception_traceback(error),
            )
            return HttpResponse(
                SERVER_ERROR_PAGE.format(error_id=escape(event.id)), status=500
            )


#: Shown to visitors when a page cannot be rendered. Deliberately plain: it
#: must not depend on the theme or anything else that may be what failed.
SERVER_ERROR_PAGE = (
    "<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
    "<title>Something went wrong</title></head><body>"
    "<h1>Something went wrong</h1>"
    "<p>This page could not be shown. Please try again later.</p>"
    "<p><small>Error id: {error_id}</small></p></body></html>"
)


_runtime: MCMSRuntime | None = None
_runtime_lock = threading.Lock()


def _app(label: str) -> Any:
    """
    Return an installed app's config, typed as Any.

    MCMS app configs add attributes (registries, managers) in ``ready()`` that
    Django's ``AppConfig`` type does not declare.
    """
    return apps.get_app_config(label)


def build_runtime() -> MCMSRuntime:
    """Create a runtime from the installed MCMS apps. Has no side effects."""
    data = _app("mcms_data")
    return MCMSRuntime(
        component_registry=_app("mcms_components").component_registry,
        data_registry=data.data_registry,
        data_context_executor=data.data_context_executor,
        design_manager=_app("mcms_design").manager,
        page_repository=PageRepository(),
        plugin_manager=_app("mcms_plugins").plugin_manager,
        layout_manager=_app("mcms_layouts").layout_manager,
    )


def get_runtime() -> MCMSRuntime:
    """
    Return the process-wide runtime, creating it on first use.

    Safe to call from several threads at once.
    """
    global _runtime
    if _runtime is None:
        with _runtime_lock:
            if _runtime is None:
                _runtime = build_runtime()
    return _runtime


def reset_runtime() -> None:
    """Forget the current runtime so the next get_runtime() builds a new one (tests)."""
    global _runtime
    with _runtime_lock:
        _runtime = None
