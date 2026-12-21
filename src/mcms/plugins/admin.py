"""
The plugins admin, for superusers only.

Plugins add scripts to every page, so only active superusers may see or
change them. Uploading asks the superuser to accept that an uploaded plugin is
not reviewed. Turning plugins on and off, allowing editor scripts, and removing
go through :class:`~mcms.plugins.manager.PluginManager`, which checks
dependencies; refusals are shown as messages.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from django.apps import apps
from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied
from django.db.models import QuerySet
from django.forms import ModelForm
from django.http import HttpRequest, HttpResponse, HttpResponseNotAllowed
from django.shortcuts import redirect
from django.template.response import TemplateResponse
from django.urls import URLPattern, path, reverse
from django.utils.html import format_html
from django.utils.safestring import mark_safe

from mcms.plugins.exceptions import PluginError, PluginStoreError
from mcms.plugins.forms import FileUploadForm
from mcms.plugins.manager import PluginManager
from mcms.plugins.models.plugin import PluginModel
from mcms.plugins.requirements import normalise, running_version

if TYPE_CHECKING:
    _ModelAdmin = admin.ModelAdmin[PluginModel]
else:
    # Only subscriptable for the type checker.
    _ModelAdmin = admin.ModelAdmin


def _plugin_manager() -> PluginManager:
    """Return the plugin manager owned by the plugins app."""
    config: Any = apps.get_app_config("mcms_plugins")
    manager: PluginManager = config.plugin_manager
    return manager


def _is_superuser(request: HttpRequest) -> bool:
    """Whether the request's user is an active superuser."""
    user: Any = request.user
    return bool(user.is_active and user.is_superuser)


@admin.register(PluginModel)
class PluginAdmin(_ModelAdmin):
    """List, upload, turn on and off, and remove plugins."""

    list_display = (
        "name",
        "identifier",
        "version",
        "source",
        "reviewed",
        "active",
        "editor_assets_allowed",
    )
    list_editable = ("active",)
    change_list_template = "admin/mcms_plugins/pluginmodel/change_list.html"
    list_filter = ("active", "source", "reviewed")
    fields = (
        "name",
        "identifier",
        "version",
        "author",
        "description",
        "source",
        "reviewed",
        "active",
        "editor_assets_allowed",
        "checksum",
        "installed_at",
        "installed_by",
        "update",
        "versions_overview",
    )
    readonly_fields = (
        "update",
        "versions_overview",
        "name",
        "identifier",
        "version",
        "author",
        "description",
        "source",
        "reviewed",
        "checksum",
        "installed_at",
        "installed_by",
    )

    # --- Superusers only ---------------------------------------------------------

    def has_view_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        """Only superusers see plugins."""
        return _is_superuser(request)

    def has_add_permission(self, request: HttpRequest) -> bool:
        """Only superusers upload plugins."""
        return _is_superuser(request)

    def has_change_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        """Only superusers turn plugins on and off."""
        return _is_superuser(request)

    def has_delete_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        """Only superusers remove plugins."""
        return _is_superuser(request)

    def has_module_permission(self, request: HttpRequest) -> bool:
        """Only superusers see the plugins section."""
        return _is_superuser(request)

    # --- Uploading ------------------------------------------------------------------

    def add_view(
        self,
        request: HttpRequest,
        form_url: str = "",
        extra_context: dict[str, object] | None = None,
    ) -> HttpResponse:
        """Show and handle the upload form (replaces the admin's add view)."""
        # This view replaces the admin's own add view, so it must repeat the
        # admin's permission check.
        if not self.has_add_permission(request):
            raise PermissionDenied

        manager = _plugin_manager()
        if request.method == "POST":
            form = FileUploadForm(request.POST, request.FILES)
            if form.is_valid() and manager.configured:
                user: Any = request.user
                before = {record.identifier for record in manager.repository.all()}
                try:
                    record = manager.install_upload(
                        form.cleaned_data["upload"], installed_by=user.get_username()
                    )
                except PluginError as error:
                    form.add_error(None, str(error))
                else:
                    if record.identifier in before:
                        message = (
                            f"{record.name} is now version {record.version} (not "
                            "reviewed). The previous version is kept for rolling back."
                        )
                    else:
                        message = (
                            f"{record.name} {record.version} is installed. It is off: "
                            "turn it on below when you are ready."
                        )
                    self.message_user(request, message, messages.SUCCESS)
                    return redirect("admin:mcms_plugins_pluginmodel_changelist")
        else:
            form = FileUploadForm()

        context = {
            **self.admin_site.each_context(request),
            "opts": self.model._meta,
            "title": "Upload a plugin",
            "form": form,
            "configured": manager.configured,
            **(extra_context or {}),
        }
        return TemplateResponse(
            request, "admin/mcms_plugins/pluginmodel/upload.html", context
        )

    # --- The list: installed plugins, and the bundled ones -------------------------

    def changelist_view(
        self, request: HttpRequest, extra_context: dict[str, Any] | None = None
    ) -> HttpResponse:
        """
        List the installed plugins, with the bundled ones above them.

        Bundled plugins have no database record (they ship with MCMS and are
        always on), so the admin's own list cannot show them (O6).
        """
        manager = _plugin_manager()
        bundled = [
            {
                "name": plugin.name,
                "identifier": plugin.identifier,
                "version": plugin.version,
                "description": plugin.description,
                "assets": ", ".join(
                    f"{len(plugin.resources(kind))} {label}"
                    for kind, label in (
                        ("templates", "templates"),
                        ("js", "scripts"),
                        ("css", "styles"),
                        ("editor_js", "editor scripts"),
                    )
                    if plugin.resources(kind)
                )
                or "—",
            }
            for plugin in sorted(
                manager.plugin_registry.values(), key=lambda item: item.name.lower()
            )
        ]
        return super().changelist_view(
            request, {"bundled_plugins": bundled, **(extra_context or {})}
        )

    # --- The plugin store ------------------------------------------------------------

    def get_urls(self) -> list[URLPattern]:
        """Add the store page before the admin's own URLs."""
        store = path(
            "store/",
            self.admin_site.admin_view(self.store_view),
            name="mcms_plugins_pluginmodel_store",
        )
        rollback = path(
            "<path:object_id>/rollback/",
            self.admin_site.admin_view(self.rollback_view),
            name="mcms_plugins_pluginmodel_rollback",
        )
        urls: list[URLPattern] = [store, rollback, *super().get_urls()]
        return urls

    # --- Versions: updates and rollback ---------------------------------------------------

    def get_list_display(self, request: HttpRequest) -> tuple[Any, ...]:
        """Add an "Update" column, from the store index if it is cached."""
        updates = _plugin_manager().available_updates()

        @admin.display(description="Update")
        def update(obj: PluginModel) -> str:
            version = updates.get(obj.identifier)
            return f"{version} in the store" if version else ""

        return (*self.list_display, update)

    @admin.display(description="Update")
    def update(self, obj: PluginModel) -> str:
        """A button to update from the store, when it lists a newer version."""
        version = _plugin_manager().available_updates().get(obj.identifier)
        if not version:
            return "No newer version in the store (as of the last time it was read)."
        return format_html(
            '<button type="submit" class="button" name="identifier" value="{}" '
            'formaction="{}" formmethod="post" formnovalidate>Update to {}</button>'
            ' <span class="help">Reviewed by 7th Pixel Studio. The current '
            "version is kept for rolling back.</span>",
            obj.identifier,
            reverse("admin:mcms_plugins_pluginmodel_store"),
            version,
        )

    @admin.display(description="Versions")
    def versions_overview(self, obj: PluginModel) -> str:
        """The plugin's versions, with a button to roll back to each kept one."""
        rows = []
        rollback_url = reverse("admin:mcms_plugins_pluginmodel_rollback", args=[obj.pk])
        for entry in _plugin_manager().versions(obj.identifier):
            if entry.version == obj.version:
                action = format_html("<strong>{}</strong>", "Current")
            elif entry.files_kept:
                action = format_html(
                    '<button type="submit" class="button" name="version" value="{}" '
                    'formaction="{}" formmethod="post" formnovalidate>'
                    "Roll back to {}</button>",
                    entry.version,
                    rollback_url,
                    entry.version,
                )
            else:
                action = format_html("{}", "Files removed")
            rows.append(
                format_html(
                    "<tr><td>{}</td><td>{}</td><td>{}</td><td>{}</td><td>{}</td></tr>",
                    entry.version,
                    "store, reviewed" if entry.reviewed else entry.source.value,
                    entry.installed_at.strftime("%Y-%m-%d %H:%M")
                    if entry.installed_at
                    else "",
                    entry.installed_by,
                    action,
                )
            )
        return format_html(
            "<table><thead><tr><th>Version</th><th>Source</th><th>Installed</th>"
            "<th>By</th><th></th></tr></thead><tbody>{}</tbody></table>",
            mark_safe("".join(rows)),  # each row is built with format_html
        )

    def rollback_view(self, request: HttpRequest, object_id: str) -> HttpResponse:
        """Roll a plugin back to a kept version (POST ``version``)."""
        if request.method != "POST":
            return HttpResponseNotAllowed(["POST"])
        obj = self.get_object(request, object_id)
        if obj is None or not self.has_change_permission(request, obj):
            raise PermissionDenied
        version = str(request.POST.get("version", "")) or None
        try:
            record = _plugin_manager().rollback(obj.identifier, version)
        except PluginError as error:
            self.message_user(request, str(error), messages.ERROR)
        else:
            self.message_user(
                request,
                f"{record.name} is back at version {record.version}.",
                messages.SUCCESS,
            )
        return redirect("admin:mcms_plugins_pluginmodel_change", obj.pk)

    def store_view(self, request: HttpRequest) -> HttpResponse:
        """List the store's plugins; install one (POST ``identifier``)."""
        if not self.has_add_permission(request):
            raise PermissionDenied
        manager = _plugin_manager()

        if request.method == "POST":
            identifier = str(request.POST.get("identifier", ""))
            was_installed = manager.repository.exists(identifier)
            user: Any = request.user
            try:
                record = manager.install_from_store(
                    identifier, installed_by=user.get_username()
                )
            except PluginError as failure:
                self.message_user(request, str(failure), messages.ERROR)
                return redirect("admin:mcms_plugins_pluginmodel_store")
            if was_installed:
                self.message_user(
                    request,
                    f"{record.name} is updated to {record.version}. The previous "
                    "version is kept for rolling back.",
                    messages.SUCCESS,
                )
            else:
                self.message_user(
                    request,
                    f"{record.name} {record.version} is installed from the store. It "
                    "is off: turn it on below when you are ready.",
                    messages.SUCCESS,
                )
            return redirect("admin:mcms_plugins_pluginmodel_changelist")

        index = None
        problem = ""
        try:
            index = manager.store_index(refresh=bool(request.GET.get("refresh")))
        except PluginStoreError as store_error:
            problem = str(store_error)
        installed = {record.identifier: record for record in manager.repository.all()}
        bundled = set(manager.plugin_registry.keys())
        updates = manager.available_updates(index) if index else {}
        rows = []
        for plugin in index.plugins if index else ():
            rows.append(
                {
                    "plugin": plugin,
                    "latest": plugin.latest,
                    "requires": normalise(plugin.latest.requires_mcms),
                    "installed": installed.get(plugin.identifier),
                    "update": updates.get(plugin.identifier, ""),
                    "bundled": plugin.identifier in bundled,
                }
            )
        context = {
            **self.admin_site.each_context(request),
            "opts": self.model._meta,
            "title": "Plugin store",
            "rows": rows,
            "error": problem,
            "configured": manager.configured,
            "mcms_version": running_version(),
        }
        return TemplateResponse(
            request, "admin/mcms_plugins/pluginmodel/store.html", context
        )

    # --- Turning on and off, editor scripts -----------------------------------------------

    def save_model(
        self, request: HttpRequest, obj: PluginModel, form: ModelForm[Any], change: bool
    ) -> None:
        """Apply changes through the manager (which checks dependencies)."""
        if not change:
            return
        manager = _plugin_manager()
        try:
            if "editor_assets_allowed" in form.changed_data:
                manager.set_editor_assets_allowed(
                    obj.identifier, obj.editor_assets_allowed
                )
            if "active" in form.changed_data:
                if obj.active:
                    manager.activate(obj.identifier)
                else:
                    manager.deactivate(obj.identifier)
        except PluginError as error:
            self.message_user(request, str(error), messages.ERROR)

    # --- Removing ----------------------------------------------------------------------

    def delete_view(
        self,
        request: HttpRequest,
        object_id: str,
        extra_context: dict[str, Any] | None = None,
    ) -> HttpResponse:
        """Refuse before asking for confirmation if a plugin that is on needs it."""
        obj = self.get_object(request, object_id)
        if obj is not None:
            needed_by = _plugin_manager().dependants(obj.identifier)
            if needed_by:
                self.message_user(
                    request,
                    f"{obj.name} cannot be removed: "
                    + ", ".join(needed_by)
                    + " depend(s) on it. Turn those off first.",
                    messages.ERROR,
                )
                return redirect("admin:mcms_plugins_pluginmodel_change", obj.pk)
        return super().delete_view(request, object_id, extra_context)

    def delete_model(self, request: HttpRequest, obj: PluginModel) -> None:
        """Remove the plugin and its files (refused if a plugin that is on needs it)."""
        try:
            _plugin_manager().uninstall(obj.identifier)
        except PluginError as error:
            self.message_user(request, str(error), messages.ERROR)

    def delete_queryset(
        self, request: HttpRequest, queryset: QuerySet[PluginModel]
    ) -> None:
        """Remove each selected plugin like :meth:`delete_model`."""
        for obj in queryset:
            self.delete_model(request, obj)


# The settings a site gives a plugin (M13a).
from mcms.plugins import settings_admin  # noqa: E402, F401
