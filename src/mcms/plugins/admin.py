from typing import Any

from django.apps import apps
from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.template.response import TemplateResponse

from mcms.plugins.forms import FileUploadForm
from mcms.plugins.manager import PluginManager
from mcms.plugins.models.plugin import PluginModel


def _plugin_manager() -> PluginManager:
    """Return the plugin manager owned by the plugins app."""
    manager: PluginManager = apps.get_app_config("mcms_plugins").plugin_manager
    return manager


@admin.register(PluginModel)
class PluginAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "identifier",
        "version",
        "author",
        "active",
    )

    fields = ("active",)

    list_editable = ("active",)

    # Plugins add code that runs on every page, so only superusers manage them.

    def has_view_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        return bool(request.user.is_active and request.user.is_superuser)

    def has_add_permission(self, request: HttpRequest) -> bool:
        return bool(request.user.is_active and request.user.is_superuser)

    def has_change_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        return bool(request.user.is_active and request.user.is_superuser)

    def has_delete_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        return bool(request.user.is_active and request.user.is_superuser)

    def has_module_permission(self, request: HttpRequest) -> bool:
        return bool(request.user.is_active and request.user.is_superuser)

    def add_view(
        self,
        request: HttpRequest,
        form_url: str = "",
        extra_context: dict[str, object] | None = None,
    ) -> HttpResponse:
        """
        Display and process the plugin upload form. Superusers only.
        """
        # This view replaces the admin's own add view, so it must repeat the
        # admin's permission check.
        if not self.has_add_permission(request):
            raise PermissionDenied

        if request.method == "POST":
            form = FileUploadForm(request.POST, request.FILES)

            if form.is_valid():
                uploaded_file = form.cleaned_data["upload"]
                _plugin_manager().install_upload(uploaded_file)

                self.message_user(
                    request,
                    "Plugin uploaded successfully.",
                    messages.SUCCESS,
                )

                return redirect(
                    "admin:mcms_plugins_pluginmodel_changelist",
                )

        else:
            form = FileUploadForm()

        context = {
            **self.admin_site.each_context(request),
            "title": "Upload files",
            "form": form,
            **(extra_context or {}),
        }

        return TemplateResponse(
            request,
            "admin/mcms_plugins/pluginmodel/upload.html",
            context,
        )

    def save_model(
        self, request: HttpRequest, obj: Any, form: Any, change: Any
    ) -> None:
        if change:
            plugin_manager = _plugin_manager()
            if obj.active:
                plugin_manager.activate(obj.identifier)
            else:
                plugin_manager.deactivate(obj.identifier)

    def delete_model(self, request: HttpRequest, obj: Any) -> None:
        _plugin_manager().uninstall(obj.identifier)
