"""
The theme store admin, for superusers only.

* **Store themes** lists the installed versions, with the sites that use
  each and a **Load starter** button.
* **Theme store** lists the store's themes with screenshots; each has a
  preview page (the store's preview inside the admin, at desktop and phone
  widths) with **Install** (or **Install x.y.z beside**, for a newer
  version).
* **Load starter** shows what a starter would add to a site, then adds it.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from django.contrib import admin, messages
from django.contrib.sites.models import Site
from django.core.exceptions import PermissionDenied
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.template.response import TemplateResponse
from django.urls import URLPattern, path, reverse
from django.utils.html import format_html, format_html_join

from mcms.plugins.requirements import normalise, running_version
from mcms.themestore import manager
from mcms.themestore.exceptions import PluginsNeededError, ThemeStoreError
from mcms.themestore.models import StoreThemeModel
from mcms.themestore.store import version_key

if TYPE_CHECKING:
    _ModelAdmin = admin.ModelAdmin[StoreThemeModel]
else:
    _ModelAdmin = admin.ModelAdmin


def _is_superuser(request: HttpRequest) -> bool:
    user: Any = request.user
    return bool(user.is_active and user.is_superuser)


@admin.register(StoreThemeModel)
class StoreThemeAdmin(_ModelAdmin):
    """Installed store themes, the store, previews and starters."""

    list_display = (
        "__str__",
        "installed_as",
        "sites",
        "source",
        "installed_at",
        "starter",
    )
    list_display_links = None
    change_list_template = "admin/mcms_themestore/storethememodel/change_list.html"

    def has_module_permission(self, request: HttpRequest) -> bool:
        """Superusers only."""
        return _is_superuser(request)

    def has_view_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        """Superusers only."""
        return _is_superuser(request)

    def has_add_permission(self, request: HttpRequest) -> bool:
        """Records are made by installing."""
        return False

    def has_change_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        """Installed versions are not edited here."""
        return False

    def has_delete_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        """Removed with their theme (Themes › delete)."""
        return False

    # --- Columns ------------------------------------------------------------------------

    @admin.display(description="Installed as")
    def installed_as(self, obj: StoreThemeModel) -> str:
        """The theme, linked to its admin page."""
        url = reverse("admin:mcms_design_thememodel_change", args=[obj.theme.pk])
        return format_html(
            '<a href="{}">{}</a> <code>{}</code>',
            url,
            obj.theme.name,
            obj.theme.identifier,
        )

    @admin.display(description="Chosen by sites")
    def sites(self, obj: StoreThemeModel) -> str:
        """The sites whose settings choose this version."""
        related: Any = getattr(obj.theme, "mcms_sites", None)
        names = (
            sorted(str(item.site) for item in related.all())
            if related is not None
            else []
        )
        return ", ".join(names) or "—"

    @admin.display(description="Source")
    def source(self, obj: StoreThemeModel) -> str:
        """The reviewed commit, or "package file"."""
        if not obj.from_store:
            return "Package file (not reviewed)"
        url = f"https://github.com/{obj.repository}/tree/{obj.commit}"
        return format_html(
            '<a href="{}" rel="noopener">{}@{}</a>', url, obj.repository, obj.commit[:7]
        )

    @admin.display(description="Starter")
    def starter(self, obj: StoreThemeModel) -> str:
        """The Load starter button."""
        url = reverse("admin:mcms_themestore_storethememodel_starter", args=[obj.pk])
        return format_html('<a class="button" href="{}">Load starter…</a>', url)

    # --- Pages --------------------------------------------------------------------------

    def get_urls(self) -> list[URLPattern]:
        """The store, preview and starter pages, before the admin's own."""
        wrap = self.admin_site.admin_view
        urls: list[URLPattern] = [
            path(
                "store/",
                wrap(self.store_view),
                name="mcms_themestore_storethememodel_store",
            ),
            path(
                "store/<slug:identifier>/",
                wrap(self.preview_view),
                name="mcms_themestore_storethememodel_preview",
            ),
            path(
                "<int:object_id>/starter/",
                wrap(self.starter_view),
                name="mcms_themestore_storethememodel_starter",
            ),
            *super().get_urls(),
        ]
        return urls

    def _context(
        self, request: HttpRequest, title: str, **extra: Any
    ) -> dict[str, Any]:
        return {
            **self.admin_site.each_context(request),
            "opts": self.model._meta,
            "title": title,
            "mcms_version": running_version(),
            **extra,
        }

    def _install(self, request: HttpRequest) -> HttpResponse:
        """
        POST ``identifier`` (and ``version``): install from the store.

        If the theme needs plugins that are not ready, a page lists them and
        asks to install them with the theme (POST again with ``with_plugins``).
        """
        identifier = str(request.POST.get("identifier", ""))
        version = str(request.POST.get("version", "")) or None
        user: Any = request.user
        try:
            record = manager.install_from_store(
                identifier,
                version=version,
                installed_by=user.get_username(),
                with_plugins=bool(request.POST.get("with_plugins")),
            )
        except PluginsNeededError as needed:
            return TemplateResponse(
                request,
                "admin/mcms_themestore/storethememodel/plugins.html",
                self._context(
                    request,
                    f"Plugins for {identifier} {version or ''}".strip(),
                    identifier=identifier,
                    version=version or "",
                    needs=needed.needs,
                    action=request.path,
                ),
            )
        except ThemeStoreError as failure:
            self.message_user(request, str(failure), messages.ERROR)
            return redirect(request.path)
        self.message_user(
            request,
            f"{record} is installed as the theme '{record.theme.name}'. No site uses it "
            "yet: choose it in a site's settings, or load its starter below.",
            messages.SUCCESS,
        )
        return redirect("admin:mcms_themestore_storethememodel_changelist")

    def store_view(self, request: HttpRequest) -> HttpResponse:
        """The store's themes, with screenshots."""
        if not _is_superuser(request):
            raise PermissionDenied
        if request.method == "POST":
            return self._install(request)
        index = None
        problem = ""
        try:
            index = manager.store_index(refresh=bool(request.GET.get("refresh")))
        except ThemeStoreError as error:
            problem = str(error)
        installed = manager.installed_versions()
        updates = manager.available_updates(index) if index else {}
        rows = [
            {
                "theme": item,
                "latest": item.latest,
                "requires": normalise(item.latest.requires_mcms),
                "installed": [
                    record.version for record in installed.get(item.identifier, [])
                ],
                "update": updates.get(item.identifier, ""),
                "screenshot": item.screenshot_url("desktop"),
            }
            for item in (index.themes if index else ())
        ]
        return TemplateResponse(
            request,
            "admin/mcms_themestore/storethememodel/store.html",
            self._context(request, "Theme store", rows=rows, error=problem),
        )

    def preview_view(self, request: HttpRequest, identifier: str) -> HttpResponse:
        """A store theme's preview inside the admin, with its versions."""
        if not _is_superuser(request):
            raise PermissionDenied
        if request.method == "POST":
            return self._install(request)
        try:
            index = manager.store_index()
        except ThemeStoreError as error:
            self.message_user(request, str(error), messages.ERROR)
            return redirect("admin:mcms_themestore_storethememodel_store")
        listed = index.get(identifier)
        if listed is None:
            raise Http404("No such theme in the store.")
        version = str(request.GET.get("version", "")) or listed.latest.version
        release = listed.release(version)
        if release is None:
            raise Http404("No such version.")
        installed = [
            record.version
            for record in manager.installed_versions().get(identifier, [])
        ]
        versions = sorted(
            listed.releases,
            key=lambda item: version_key(item.version),
            reverse=True,
        )
        return TemplateResponse(
            request,
            "admin/mcms_themestore/storethememodel/preview.html",
            self._context(
                request,
                f"{listed.name} {release.version}",
                theme=listed,
                release=release,
                versions=versions,
                requires=normalise(release.requires_mcms),
                installed=installed,
                preview=listed.preview_url(release.version),
                desktop=listed.screenshot_url("desktop", release.version),
                phone=listed.screenshot_url("phone", release.version),
            ),
        )

    def starter_view(self, request: HttpRequest, object_id: int) -> HttpResponse:
        """Show what a starter adds to a site; add it on POST."""
        if not _is_superuser(request):
            raise PermissionDenied
        record = get_object_or_404(
            StoreThemeModel.objects.select_related("theme"), pk=object_id
        )
        sites = list(Site.objects.order_by("domain"))
        try:
            site_id = int(
                request.POST.get("site")
                or request.GET.get("site")
                or (sites[0].pk if sites else 0)
            )
        except ValueError:
            site_id = 0
        site = next((item for item in sites if item.pk == site_id), None)
        if request.method == "POST" and site is not None:
            try:
                added = manager.load_starter(
                    record,
                    site.pk,
                    use_theme=bool(request.POST.get("use_theme")),
                    publish=bool(request.POST.get("publish")),
                )
            except ThemeStoreError as failure:
                self.message_user(
                    request, f"Nothing was added: {failure}", messages.ERROR
                )
            else:
                self.message_user(
                    request,
                    format_html(
                        "Added to {}: {}",
                        site,
                        format_html_join(", ", "{}", ((line,) for line in added)),
                    ),
                    messages.SUCCESS,
                )
                return redirect("admin:mcms_themestore_storethememodel_changelist")
        plan = manager.plan_starter(record, site.pk) if site is not None else None
        return TemplateResponse(
            request,
            "admin/mcms_themestore/storethememodel/starter.html",
            self._context(
                request,
                f"Load the starter of {record}",
                record=record,
                sites=sites,
                site=site,
                plan=plan,
                credits=manager.credits_of(record),
            ),
        )
