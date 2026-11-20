from typing import Any

from django.http import HttpRequest, HttpResponse
from django.contrib import admin, messages
from django.shortcuts import redirect
from django.template.response import TemplateResponse

from mcms_plugins.models.plugin import PluginModel

from mcms_plugins.manager import PluginManager
from mcms_plugins.forms import FileUploadForm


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

    def add_view(
        self,
        request: HttpRequest,
        form_url: str = "",
        extra_context: dict[str, object] | None = None,
    ) -> HttpResponse:
        """
        Display and process the MCMS file upload form.
        """
        from django.apps import apps

        if request.method == "POST":
            form = FileUploadForm(request.POST, request.FILES)

            if form.is_valid():
                uploaded_file = form.cleaned_data["upload"]
                apps.get_app_config("mcms").runtime.plugin_manager.install_upload(
                    uploaded_file
                )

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
            from django.apps import apps

            plugin_manager: PluginManager = apps.get_app_config(
                "mcms"
            ).runtime.plugin_manager
            if obj.active:
                plugin_manager.activate(obj.identifier)
            else:
                plugin_manager.deactivate(obj.identifier)

    def delete_model(self, request: HttpRequest, obj: Any) -> None:
        from django.apps import apps

        apps.get_app_config("mcms").runtime.plugin_manager.uninstall(obj.identifier)
