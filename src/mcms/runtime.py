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
import json
import threading
from collections.abc import Mapping
from html import escape
from pathlib import Path
from typing import Any

from django.apps import apps
from django.conf import settings
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import ImproperlyConfigured
from django.http import (
    Http404,
    HttpRequest,
    HttpResponse,
    HttpResponseNotFound,
    HttpResponsePermanentRedirect,
    HttpResponseRedirect,
)
from django.middleware.csrf import get_token
from django.template.loader import render_to_string
from django.templatetags.static import static
from django.utils.cache import patch_cache_control, patch_vary_headers
from django.utils.http import urlencode
from django.utils.safestring import mark_safe

from mcms.components.registry import ComponentRegistry
from mcms.core.access import LockedAction, Viewer, viewer_for
from mcms.core.event_codes import EventCode
from mcms.core.event_collector import MCMSEventCollector
from mcms.core.events import Severity, format_exception_traceback
from mcms.core.exceptions import MCMSError
from mcms.core.settings import mcms_settings
from mcms.data.contexts.executor import DataContextExecutor
from mcms.data.exceptions import DataNotFoundError
from mcms.data.registry import DataRegistry
from mcms.design.context import DesignContext
from mcms.design.exceptions import ThemeRepositoryError
from mcms.design.manager import DesignManager
from mcms.design.repository import ThemeRepository
from mcms.design.theme import Theme
from mcms.files.images import ImageDetails
from mcms.layouts.layout import MCMSLayout
from mcms.layouts.manager import LayoutManager
from mcms.menus.lookup import SiteMenus
from mcms.pages.page import Page
from mcms.pages.repository import PageRepository
from mcms.pages.routing import PageMatch, RedirectMatch, find_page, is_pattern
from mcms.plugins.manager import PluginManager
from mcms.plugins.setting_fields import css_name
from mcms.render.exceptions import RenderTreeValidationError
from mcms.render.node import RenderNode
from mcms.render.renderer import Renderer, RenderMode, RenderReport
from mcms.render.serialization import RenderTreeSerializer
from mcms.render.tree import RenderTree
from mcms.sections.lookup import SiteSections
from mcms.sites.services import (
    current_site,
    not_found_path_for_site,
    resolve_site_id,
    theme_identifier_for_site,
)

#: The theme used when no theme in the database is marked active.
DEFAULT_THEME_PATH: Path = (
    Path(__file__).resolve().parent / "design" / "themes" / "default-theme.json"
)

#: How long browsers may keep a permanent (301) redirect, in seconds. Without
#: a limit they keep it indefinitely, so deleting or changing a redirect (or
#: publishing a page at the old path) had no effect for anyone who had
#: followed it (C55). Search engines still treat the redirect as permanent.
REDIRECT_MAX_AGE = 3600


def permanent_redirect(location: str) -> HttpResponsePermanentRedirect:
    """Return a 301 response that browsers re-check after an hour."""
    response = HttpResponsePermanentRedirect(location)
    response["Cache-Control"] = f"max-age={REDIRECT_MAX_AGE}"
    return response


class LibraryImages:
    """
    The file library, as the renderer's image lookup.

    The file manager is looked up when an image is shown (its storage comes
    from the settings); without ``MCMS_FILES_*`` settings, images are written
    as they are.
    """

    def image_for_url(self, url: str, /) -> ImageDetails | None:
        """Return how to show the library image at ``url``; ``None`` if it is not one."""
        try:
            config: Any = apps.get_app_config("mcms_files")
            manager = config.file_manager
        except (LookupError, ImproperlyConfigured):
            return None
        details: ImageDetails | None = manager.image_for_url(url)
        return details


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

        self.renderer = Renderer(
            component_registry, data_context_executor, image_lookup=LibraryImages()
        )
        self.serializer = RenderTreeSerializer()
        self.theme_repository = ThemeRepository(
            design_manager.importer, design_manager.exporter
        )

        # An Event, not a bool: the second check inside the lock (another thread
        # may have finished while this one waited) must not be narrowed away.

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

    def sections_for(self, site_id: int | None = None) -> SiteSections | None:
        """
        The published shared sections of a site (the default site for ``None``).

        ``None`` when no site is given and ``SITE_ID`` is not set: shared
        sections then show nothing.
        """
        try:
            return SiteSections(resolve_site_id(site_id))
        except MCMSError:
            return None

    def menus_for(self, site_id: int | None = None) -> SiteMenus | None:
        """
        The menus of a site (the default site for ``None``).

        ``None`` when no site is given and ``SITE_ID`` is not set: menus then
        show nothing.
        """
        try:
            return SiteMenus(resolve_site_id(site_id))
        except MCMSError:
            return None

    def page_tree(
        self, page: Page, event_collector: MCMSEventCollector | None = None
    ) -> RenderTree:
        """
        Return the tree to render for ``page``: its content inside its layout.

        A page without a layout, or whose layout no longer exists, is rendered
        on its own. A layout that cannot hold the page (no content node, or
        joining fails) never stops the page: the page is rendered on its own
        and ``render.layout_unusable`` is reported.
        """
        if not page.layout:
            return page.render_tree
        try:
            layout = self.get_layout(page.layout, page.site_id)
            if layout is None:
                return page.render_tree
            return self.layout_manager.join_layout_to_content(layout, page.render_tree)
        except Exception as error:
            (event_collector or MCMSEventCollector()).emit(
                severity=Severity.WARNING,
                code=EventCode.RENDER_LAYOUT_UNUSABLE,
                message=(
                    f"The page {page.path!r} is shown without its layout "
                    f"{page.layout!r}: {error}"
                ),
                operation="render.layout",
                traceback=format_exception_traceback(error),
            )
            return page.render_tree

    # --- Plugins ----------------------------------------------------------

    def plugin_script_tags(self) -> str:
        """Return ``<script>`` tags for the public scripts of the plugins that are on."""
        return self.plugin_manager.script_tags()

    def plugin_style_tags(self) -> str:
        """Return ``<link>`` tags for the public styles of the plugins that are on."""
        return self.plugin_manager.style_tags()

    # --- Pages ------------------------------------------------------------

    def plugin_settings_for(self, site_id: int | None) -> dict[str, dict[str, Any]]:
        """
        The setting values of the plugins that are on, for a site
        (``{plugin: {setting: value}}``); none without a site.
        """
        try:
            return self.plugin_manager.settings_for(resolve_site_id(site_id))
        except MCMSError:
            return {}

    def page_document(
        self,
        request: HttpRequest,
        page: Page,
        body: str,
        css: str,
        plugin_settings: Mapping[str, Mapping[str, Any]] | None = None,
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
        if plugin_settings is None:
            plugin_settings = self.plugin_settings_for(page.site_id)
        css += settings_css(
            plugin_settings, self.plugin_manager.plugins_with_settings()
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
            "scripts": mark_safe(
                settings_script_tags(plugin_settings) + self.plugin_script_tags()
            ),
            "styles": mark_safe(self.plugin_style_tags()),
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
        viewer: Viewer | None = None,
        report: RenderReport | None = None,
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
        viewer:
            Who it is for; by default the request's viewer
            (:func:`mcms.core.access.viewer_for`). The page's own access rule
            is not checked here (:meth:`page_response` does); its elements'
            rules are.
        report:
            Filled in with whether the HTML depends on the viewer.

        Raises
        ------
        RenderTreeValidationError
            If the page's tree is structurally broken.
        DataNotFoundError
            If a required data context found nothing (answer 404).
        """
        design_context = self.design_context(site_id=page.site_id)
        events = (
            event_collector if event_collector is not None else MCMSEventCollector()
        )
        tree = self.page_tree(page, events)
        who = viewer if viewer is not None else viewer_for(request)
        plugin_settings = self.plugin_settings_for(page.site_id)

        def render(tree: RenderTree) -> str:
            return self.renderer.render(
                tree,
                design_context,
                request,
                event_collector=events,
                csrf_context={"csrf_token": get_token(request)},
                mode=mode,
                url_parameters=url_parameters,
                viewer=who,
                report=report,
                sections=self.sections_for(page.site_id),
                menus=self.menus_for(page.site_id),
                plugin_settings=plugin_settings,
            )

        try:
            body = render(tree)
        except DataNotFoundError:
            raise
        except Exception as error:
            if tree is page.render_tree:
                raise
            # The page inside its layout failed as a whole: show the page
            # without the layout rather than an error page.
            events.emit(
                severity=Severity.WARNING,
                code=EventCode.RENDER_LAYOUT_UNUSABLE,
                message=(
                    f"The page {page.path!r} is shown without its layout "
                    f"{page.layout!r}: {error}"
                ),
                operation="render.layout",
                traceback=format_exception_traceback(error),
            )
            body = render(page.render_tree)
        return self.page_document(
            request, page, body, design_context.compile(), plugin_settings
        )

    def not_found_response(
        self,
        request: HttpRequest,
        event_collector: MCMSEventCollector | None = None,
    ) -> HttpResponse:
        """
        Return the "Page not found" response (status 404) for ``request``.

        The site's 404 page (Site settings) when it is published at its path,
        rendered like any page at the requested address; otherwise MCMS's
        default page in the site's theme. A 404 page that cannot be used is
        logged (``render.not_found_page_unusable``) and the default is shown.
        """
        events = (
            event_collector if event_collector is not None else MCMSEventCollector()
        )
        try:
            site = current_site(request)
        except Http404:
            return HttpResponseNotFound(NOT_FOUND_FALLBACK)

        path = not_found_path_for_site(site.id)
        if path:
            found = find_page(path, site.id)
            problem = f"No page is published at the 404 page's path {path!r}."
            if isinstance(found, PageMatch) and not is_pattern(path):
                try:
                    return HttpResponseNotFound(
                        self.render_page(request, found.page, event_collector=events)
                    )
                except Exception as error:
                    problem = f"The 404 page at {path!r} could not be rendered: {error}"
            events.emit(
                severity=Severity.WARNING,
                code=EventCode.NOT_FOUND_PAGE_UNUSABLE,
                message=problem,
                operation="render.not_found",
            )

        page = Page(
            identifier="mcms-not-found",
            title="Page not found",
            slug="not-found",
            path=request.path,
            render_tree=default_not_found_tree(),
            site_id=site.id,
            noindex=True,
        )
        try:
            return HttpResponseNotFound(
                self.render_page(request, page, event_collector=events)
            )
        except Exception:
            return HttpResponseNotFound(NOT_FOUND_FALLBACK)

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
        if not found.page.access.rule.allows(viewer_for(request)):
            raise Http404(f"{request.path} is not shown to this visitor")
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
                    return permanent_redirect(target)
            raise
        if isinstance(found, RedirectMatch):
            if found.permanent:
                return permanent_redirect(found.location)
            return HttpResponseRedirect(found.location)
        viewer = viewer_for(request)
        access = found.page.access
        if not access.rule.allows(viewer):
            return self.locked_response(request, found.page, viewer, events)
        report = RenderReport()
        try:
            response = HttpResponse(
                self.render_page(
                    request,
                    found.page,
                    event_collector=events,
                    url_parameters=found.parameters,
                    viewer=viewer,
                    report=report,
                )
            )
            if not access.is_open or report.viewer_dependent:
                private(response)
            return response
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

    def locked_response(
        self,
        request: HttpRequest,
        page: Page,
        viewer: Viewer,
        event_collector: MCMSEventCollector | None = None,
    ) -> HttpResponse:
        """
        Return what a visitor who may not see ``page`` gets (its ``locked``).

        * sign in: guests are redirected to ``LOGIN_URL`` (and back after);
          signed-in visitors get a "no access" page (403) in the site's theme;
        * another page: a redirect there, with ``?next=`` the requested path;
        * not found: the "Page not found" response.

        Every answer is private: it depends on who asked.
        """
        access = page.access
        if access.locked is LockedAction.NOT_FOUND:
            raise Http404(f"{request.path} is not shown to this visitor")
        if access.locked is LockedAction.PAGE:
            query = urlencode({"next": request.get_full_path()})
            response: HttpResponse = HttpResponseRedirect(
                f"{access.locked_page}?{query}"
            )
        elif not viewer.signed_in:
            response = redirect_to_login(request.get_full_path())
        else:
            no_access = Page(
                identifier="mcms-no-access",
                title="No access",
                slug="no-access",
                path=request.path,
                render_tree=default_no_access_tree(),
                site_id=page.site_id,
                noindex=True,
                layout=page.layout,
            )
            try:
                body = self.render_page(
                    request, no_access, event_collector=event_collector, viewer=viewer
                )
            except Exception:
                body = NO_ACCESS_FALLBACK
            response = HttpResponse(body, status=403)
        return private(response)


def settings_script_tags(plugin_settings: Mapping[str, Mapping[str, Any]]) -> str:
    """
    The plugins' settings as JSON, and the script that offers them to plugin
    scripts (``window.MCMS.pluginSettings``); nothing when there are none.
    """
    if not plugin_settings:
        return ""
    data = json.dumps(plugin_settings, ensure_ascii=False, separators=(",", ":"))
    # As Django's json_script: nothing in the values can end the element.
    data = data.replace("<", "\\u003C").replace(">", "\\u003E").replace("&", "\\u0026")
    return (
        f'<script type="application/json" id="mcms-plugin-settings">{data}</script>\n'
        f'<script src="{escape(static("mcms/plugin_settings.js"))}" defer></script>\n'
    )


def settings_css(
    plugin_settings: Mapping[str, Mapping[str, Any]], plugins: list[Any]
) -> str:
    """
    The colour and number settings as CSS custom properties on ``:root``
    (``--plugin-cookie-consent-background: #111827;``).
    """
    lines: list[str] = []
    for plugin in plugins:
        values = plugin_settings.get(plugin.identifier, {})
        for setting in plugin.settings:
            value = values.get(setting.name)
            if setting.css and value is not None and not isinstance(value, bool):
                # Colours are checked (#RGB…) and numbers are numbers: safe in CSS.
                lines.append(
                    f"    {css_name(plugin.identifier, setting.name)}: {value};"
                )
    if not lines:
        return ""
    return "\n/* Plugin settings */\n:root {\n" + "\n".join(lines) + "\n}\n"


def private(response: HttpResponse) -> HttpResponse:
    """
    Mark ``response`` as depending on the visitor: no shared cache may keep
    it (``Cache-Control: private``), and it varies with the session cookie.
    """
    patch_cache_control(response, private=True)
    patch_vary_headers(response, ("Cookie",))
    return response


def default_no_access_tree() -> RenderTree:
    """
    Return the tree of MCMS's "No access" page, for signed-in visitors who
    may not see a page. Made of ordinary components, so the theme styles it.
    """
    tree = RenderTree(root=RenderNode("container"))
    section = RenderNode("section")
    tree.add_child(tree.root_id, section)
    tree.add_child(
        section.id, RenderNode("heading", {"level": 1, "content": "No access"})
    )
    tree.add_child(
        section.id,
        RenderNode(
            "paragraph",
            {
                "content": (
                    "Your account does not give you access to this page. If you "
                    "think it should, contact the site's owner."
                )
            },
        ),
    )
    tree.add_child(
        section.id, RenderNode("link", {"href": "/", "content": "Go to the home page"})
    )
    return tree


#: Shown when the "No access" page cannot be rendered.
NO_ACCESS_FALLBACK = (
    "<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
    "<title>No access</title></head><body>"
    "<h1>No access</h1><p>Your account does not give you access to this page.</p>"
    "<p><a href='/'>Go to the home page</a></p></body></html>"
)


#: Shown when even the default "Page not found" page cannot be rendered (an
#: unknown domain, or a broken theme). Deliberately plain.
NOT_FOUND_FALLBACK = (
    "<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'>"
    "<title>Page not found</title></head><body>"
    "<h1>Page not found</h1><p>There is no page at this address.</p>"
    "<p><a href='/'>Go to the home page</a></p></body></html>"
)


def default_not_found_tree() -> RenderTree:
    """
    Return the tree of MCMS's default "Page not found" page.

    Made of ordinary components, so the site's theme styles it.
    """
    tree = RenderTree(root=RenderNode("container"))
    section = RenderNode("section")
    tree.add_child(tree.root_id, section)
    tree.add_child(
        section.id, RenderNode("heading", {"level": 1, "content": "Page not found"})
    )
    tree.add_child(
        section.id,
        RenderNode(
            "paragraph",
            {
                "content": (
                    "There is no page at this address. It may have moved, or the "
                    "link may be mistyped."
                )
            },
        ),
    )
    tree.add_child(
        section.id, RenderNode("link", {"href": "/", "content": "Go to the home page"})
    )
    return tree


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
