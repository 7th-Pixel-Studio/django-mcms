"""
The plugin settings admin (M13a): a site's values of a plugin's settings,
for superusers.

A row is created by choosing a site and a plugin that is on and declares
settings; its page then shows a form built from the plugin's settings (MCMS
content fields). Empty values use the plugin's default.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from django import forms
from django.apps import apps
from django.contrib import admin
from django.forms import ModelForm
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.urls import reverse

from mcms.plugins.models.settings import PluginSettingsModel
from mcms.plugins.plugin import MCMSPlugin
from mcms.plugins.setting_fields import PluginSetting

if TYPE_CHECKING:
    _ModelAdmin = admin.ModelAdmin[PluginSettingsModel]
    _FormBase = forms.ModelForm[PluginSettingsModel]
else:
    # ModelAdmin and ModelForm are only subscriptable for the type checker.
    _ModelAdmin = admin.ModelAdmin
    _FormBase = forms.ModelForm

#: Prefix of the form fields of settings (``setting__message``).
FIELD_PREFIX = "setting__"


def _plugins() -> dict[str, MCMSPlugin]:
    """The plugins that are on and declare settings, by identifier."""
    config: Any = apps.get_app_config("mcms_plugins")
    return {
        plugin.identifier: plugin
        for plugin in config.plugin_manager.plugins_with_settings()
    }


def form_field(setting: PluginSetting, stored: Any) -> forms.Field:
    """Return the form field of a setting, showing its stored value."""
    shown = setting.default if stored is None or stored == "" else stored
    common: dict[str, Any] = {
        "label": setting.label,
        "required": False,
        "help_text": setting.help_text,
    }
    placeholder = (
        {} if setting.default in (None, "") else {"placeholder": str(setting.default)}
    )
    kind = setting.type
    if kind == "boolean":
        return forms.BooleanField(initial=bool(shown), **common)
    if kind == "choice":
        choices = [(str(value), label) for value, label in setting.choices]
        if not setting.required:
            choices.insert(
                0,
                (
                    "",
                    f"Default ({setting.default})"
                    if setting.default is not None
                    else "—",
                ),
            )
        return forms.ChoiceField(
            choices=choices, initial="" if stored is None else str(stored), **common
        )
    if kind == "integer":
        return forms.IntegerField(
            initial=stored,
            # Whole numbers: the manifest check allows only whole bounds.
            min_value=None if setting.minimum is None else int(setting.minimum),
            max_value=None if setting.maximum is None else int(setting.maximum),
            widget=forms.NumberInput(attrs=placeholder),
            **common,
        )
    if kind == "float":
        return forms.FloatField(
            initial=stored,
            min_value=setting.minimum,
            max_value=setting.maximum,
            widget=forms.NumberInput(attrs={"step": "any", **placeholder}),
            **common,
        )
    if kind == "long_text":
        return forms.CharField(
            initial=stored,
            max_length=setting.max_length,
            widget=forms.Textarea(attrs={"rows": 4, **placeholder}),
            **common,
        )
    if kind == "color":
        return forms.CharField(
            initial=shown,
            max_length=9,
            widget=forms.TextInput(
                attrs={"type": "color"} if _six_digits(shown) else placeholder
            ),
            **common,
        )
    if kind in ("date", "time", "datetime"):
        input_type = {"date": "date", "time": "time", "datetime": "datetime-local"}[
            kind
        ]
        return forms.CharField(
            initial=stored, widget=forms.TextInput(attrs={"type": input_type}), **common
        )
    input_type = {"url": "url", "email": "email"}.get(kind, "text")
    return forms.CharField(
        initial=stored,
        max_length=setting.max_length,
        widget=forms.TextInput(attrs={"type": input_type, **placeholder}),
        **common,
    )


def _six_digits(value: Any) -> bool:
    return isinstance(value, str) and len(value) == 7 and value.startswith("#")


class PluginSettingsForm(_FormBase):
    """A site and plugin (new rows); then the plugin's settings."""

    class Meta:
        """The row's site and plugin."""

        model = PluginSettingsModel
        fields = ("site", "plugin")

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        """Add a field per setting of the row's plugin."""
        super().__init__(*args, **kwargs)
        self.plugin_settings: tuple[PluginSetting, ...] = ()
        plugins = _plugins()
        # A new row: choose the site and the plugin first.
        if self.instance._state.adding:
            self.fields["plugin"] = forms.ChoiceField(
                label="Plugin",
                choices=[
                    (identifier, f"{plugin.name} ({identifier})")
                    for identifier, plugin in plugins.items()
                ],
                help_text="Plugins that are on and have settings.",
            )
            return
        plugin = plugins.get(self.instance.plugin)
        if plugin is None:
            return
        self.plugin_settings = plugin.settings
        stored = self.instance.values if isinstance(self.instance.values, dict) else {}
        for setting in plugin.settings:
            self.fields[FIELD_PREFIX + setting.name] = form_field(
                setting, stored.get(setting.name)
            )

    def clean(self) -> dict[str, Any]:
        """Check every setting with its content field."""
        cleaned = super().clean() or {}
        self.setting_values: dict[str, Any] = {}
        for setting in self.plugin_settings:
            key = FIELD_PREFIX + setting.name
            raw = cleaned.get(key)
            if setting.type == "choice" and raw not in (None, ""):
                raw = next(
                    (value for value, _label in setting.choices if str(value) == raw),
                    raw,
                )
            try:
                value = setting.clean(raw)
            except ValueError as error:
                self.add_error(key, str(error))
                continue
            if setting.type == "boolean":
                value = bool(raw)
            self.setting_values[setting.name] = value
        return cleaned


class PluginSettingsAdmin(_ModelAdmin):
    """A site's values of a plugin's settings; superusers only."""

    form = PluginSettingsForm
    list_display = ("plugin", "site", "updated_at", "updated_by")
    list_filter = ("site", "plugin")

    def get_readonly_fields(
        self, request: HttpRequest, obj: Any = None
    ) -> tuple[str, ...]:
        """A row's site and plugin do not change."""
        return () if obj is None else ("site", "plugin")

    def get_form(
        self, request: HttpRequest, obj: Any = None, change: bool = False, **kwargs: Any
    ) -> Any:
        """Keep the settings' fields, which the form adds itself."""
        kwargs["fields"] = None
        return super().get_form(request, obj, change=change, **kwargs)

    def get_fieldsets(self, request: HttpRequest, obj: Any = None) -> Any:
        """The row, then the plugin's settings."""
        if obj is None:
            return [(None, {"fields": ("site", "plugin")})]
        plugin = _plugins().get(obj.plugin)
        names = [
            FIELD_PREFIX + setting.name
            for setting in (plugin.settings if plugin else ())
        ]
        return [
            (None, {"fields": ("site", "plugin")}),
            (
                "Settings" if plugin else "This plugin is off or has no settings",
                {
                    "fields": names,
                    "description": (
                        "Empty values use the plugin's default. Every value is sent "
                        "to visitors' browsers: never enter a password or key."
                    ),
                },
            ),
        ]

    def save_model(
        self,
        request: HttpRequest,
        obj: PluginSettingsModel,
        form: ModelForm[Any],
        change: bool,
    ) -> None:
        """Store the checked values and who changed them."""
        values = getattr(form, "setting_values", None)
        if change and values is not None:
            obj.values = values
        obj.updated_by = request.user.get_username()
        super().save_model(request, obj, form, change)

    def response_add(
        self,
        request: HttpRequest,
        obj: PluginSettingsModel,
        post_url_continue: str | None = None,
    ) -> HttpResponse:
        """After choosing the site and plugin, show the settings."""
        if "_addanother" in request.POST:
            return super().response_add(request, obj, post_url_continue)
        return redirect(
            reverse("admin:mcms_plugins_pluginsettingsmodel_change", args=[obj.pk])
        )

    # --- Superusers only, like plugins ----------------------------------------------

    def _superuser(self, request: HttpRequest) -> bool:
        user: Any = request.user
        return bool(user.is_active and user.is_superuser)

    def has_module_permission(self, request: HttpRequest) -> bool:
        """Superusers only."""
        return self._superuser(request)

    def has_view_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        """Superusers only."""
        return self._superuser(request)

    def has_add_permission(self, request: HttpRequest) -> bool:
        """Superusers only."""
        return self._superuser(request)

    def has_change_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        """Superusers only."""
        return self._superuser(request)

    def has_delete_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        """Superusers only (deleting goes back to the defaults)."""
        return self._superuser(request)


admin.site.register(PluginSettingsModel, PluginSettingsAdmin)
