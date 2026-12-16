"""
A ModelAdmin base class for models that belong to a site.

Editors see and change only the objects of the sites they are assigned to;
superusers see everything. Used by the page and layout admins.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from django.contrib import admin
from django.contrib.sites.models import Site
from django.db.models import ForeignKey, Model, QuerySet
from django.http import HttpRequest

from mcms.sites.services import can_edit_site, editable_site_ids

if TYPE_CHECKING:
    _ModelAdmin = admin.ModelAdmin[Any]
else:
    # ModelAdmin is only subscriptable for the type checker.
    _ModelAdmin = admin.ModelAdmin


class SiteScopedModelAdmin(_ModelAdmin):
    """
    Limit an admin to the sites the user may edit.

    The model must have a ``site`` foreign key to ``django.contrib.sites``.
    """

    def get_queryset(self, request: HttpRequest) -> QuerySet[Any]:
        """Return only objects of the sites the user may edit."""
        queryset = super().get_queryset(request)
        site_ids = editable_site_ids(request.user)
        if site_ids is None:
            return queryset
        return queryset.filter(site_id__in=site_ids)

    def formfield_for_foreignkey(
        self, db_field: ForeignKey[Any, Any], request: HttpRequest, **kwargs: Any
    ) -> Any:  # ModelChoiceField; its generic-ness differs across stub versions
        """Offer only the sites the user may edit in the ``site`` field."""
        if db_field.name == "site":
            site_ids = editable_site_ids(request.user)
            if site_ids is not None:
                kwargs["queryset"] = Site.objects.filter(id__in=site_ids)
        return super().formfield_for_foreignkey(db_field, request, **kwargs)

    def _may_edit(self, request: HttpRequest, obj: Model | None) -> bool:
        """Return whether the user may edit ``obj`` (or objects in general)."""
        if obj is None:
            return True
        return can_edit_site(request.user, int(getattr(obj, "site_id")))  # noqa: B009

    def has_view_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        """Allow viewing only objects of the user's sites."""
        return super().has_view_permission(request, obj) and self._may_edit(
            request, obj
        )

    def has_change_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        """Allow changing only objects of the user's sites."""
        return super().has_change_permission(request, obj) and self._may_edit(
            request, obj
        )

    def has_delete_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        """Allow deleting only objects of the user's sites."""
        return super().has_delete_permission(request, obj) and self._may_edit(
            request, obj
        )
