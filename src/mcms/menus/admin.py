"""
The menus admin: a site's menus, and an editor of their links (pages of the
site or addresses, nested up to three levels).
"""

from __future__ import annotations

import json
from typing import TYPE_CHECKING, Any

from django import forms
from django.contrib import admin
from django.http import HttpRequest

from mcms.menus.exceptions import MenuError
from mcms.menus.items import clean_items
from mcms.menus.models.menu import MenuModel
from mcms.menus.widgets import MenuItemsWidget
from mcms.sites.admin_base import SiteScopedModelAdmin


def site_pages(site_id: int) -> list[dict[str, str]]:
    """The pages of a site a link may lead to (not those with parameters)."""
    from mcms.pages.models.pages import PageModel

    return [
        {"id": str(page.pk), "title": page.title, "path": page.path}
        for page in PageModel.objects.filter(site_id=site_id).order_by("path")
        if "<" not in page.path
    ]


if TYPE_CHECKING:
    _MenuFormBase = forms.ModelForm[MenuModel]
else:
    # ModelForm is only subscriptable for the type checker.
    _MenuFormBase = forms.ModelForm


class MenuForm(_MenuFormBase):
    """A menu's name and links; the links are checked against the site's pages."""

    class Meta:
        """The menu's fields."""

        model = MenuModel
        fields = ("site", "name", "identifier", "items")

    def clean_items(self) -> list[dict[str, Any]]:
        """Read the JSON and check every link."""
        raw = self.cleaned_data.get("items")
        if isinstance(raw, str):
            try:
                raw = json.loads(raw or "[]")
            except ValueError as error:
                raise forms.ValidationError(
                    f"The links are not valid JSON: {error}"
                ) from error
        site_id = self.instance.site_id if self.instance.pk else None
        page_ids = (
            {page["id"] for page in site_pages(site_id)}
            if site_id is not None
            else None
        )
        try:
            return clean_items(raw, page_ids=page_ids)
        except MenuError as error:
            raise forms.ValidationError(str(error)) from error


@admin.register(MenuModel)
class MenuAdmin(SiteScopedModelAdmin):
    """List, create and edit menus; editors see only their sites' menus."""

    form = MenuForm
    list_display = ("name", "site", "identifier", "links")
    list_filter = ("site",)
    search_fields = ("name", "identifier")

    def get_fields(self, request: HttpRequest, obj: Any = None) -> tuple[str, ...]:
        """New menus: site, name and identifier; then the links."""
        if obj is None:
            return ("site", "name", "identifier")
        return ("site", "name", "identifier", "items")

    def get_readonly_fields(
        self, request: HttpRequest, obj: Any = None
    ) -> tuple[str, ...]:
        """Menu elements name a menu by site and identifier: both fixed once created."""
        return () if obj is None else ("site", "identifier")

    def get_form(
        self, request: HttpRequest, obj: Any = None, change: bool = False, **kwargs: Any
    ) -> Any:
        """Give the links editor the menu's site's pages."""
        form = super().get_form(request, obj, change=change, **kwargs)
        if obj is not None and "items" in form.base_fields:
            form.base_fields["items"].widget = MenuItemsWidget(site_pages(obj.site_id))
            form.base_fields["items"].label = "Links"
            form.base_fields["items"].help_text = (
                "Each link leads to a page of this site or to an address; links "
                "can hold links, three levels deep. Changes show on the site when "
                "you save."
            )
        return form

    @admin.display(description="Links")
    def links(self, obj: MenuModel) -> int:
        """How many links the menu has, on every level."""

        def count(items: Any) -> int:
            return sum(1 + count(item.get("children") or []) for item in items or [])

        return count(obj.items if isinstance(obj.items, list) else [])
