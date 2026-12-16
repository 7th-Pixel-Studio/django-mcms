"""Admin for per-site MCMS settings. Superusers only."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from django.contrib import admin
from django.http import HttpRequest

from mcms.sites.models import SiteSettings

if TYPE_CHECKING:
    _ModelAdmin = admin.ModelAdmin[SiteSettings]
else:
    _ModelAdmin = admin.ModelAdmin


def _is_superuser(request: HttpRequest) -> bool:
    return bool(request.user.is_active and request.user.is_superuser)


@admin.register(SiteSettings)
class SiteSettingsAdmin(_ModelAdmin):
    """
    Choose each site's theme and editors.

    Only superusers manage this: it decides who may edit which site.
    """

    list_display = ("site", "theme")
    filter_horizontal = ("editors",)

    def has_module_permission(self, request: HttpRequest) -> bool:
        """Show the module to superusers only."""
        return _is_superuser(request)

    def has_view_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        """Let superusers only view site settings."""
        return _is_superuser(request)

    def has_add_permission(self, request: HttpRequest) -> bool:
        """Let superusers only add site settings."""
        return _is_superuser(request)

    def has_change_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        """Let superusers only change site settings."""
        return _is_superuser(request)

    def has_delete_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        """Let superusers only delete site settings."""
        return _is_superuser(request)
