"""
The shared sections admin: list and create sections; edit them in the MCMS
editor. A section in use cannot be deleted: the delete page lists the pages
and layouts that place it.
"""

from __future__ import annotations

from typing import Any

from django.contrib import admin
from django.forms import ModelForm
from django.http import HttpRequest
from django.urls import reverse
from django.utils.html import format_html, format_html_join

from mcms.sections.models.section import SharedSectionModel
from mcms.sections.repository import SectionRepository
from mcms.sections.usages import section_usages
from mcms.sites.admin_base import SiteScopedModelAdmin


@admin.register(SharedSectionModel)
class SharedSectionAdmin(SiteScopedModelAdmin):
    """List and create shared sections; editors see only their sites' sections."""

    list_display = ("name", "site", "identifier", "state", "used_on", "edit_with_mcms")
    list_filter = ("site",)
    search_fields = ("name", "identifier")

    def get_fields(self, request: HttpRequest, obj: Any = None) -> tuple[str, ...]:
        """The site, name and identifier; where it is used, once it exists."""
        if obj is None:
            return ("site", "name", "identifier")
        return ("site", "name", "identifier", "state", "used_on_list")

    def get_readonly_fields(self, request: HttpRequest, obj: Any = None) -> list[str]:
        """Pages refer to a section by site and identifier: both fixed once created."""
        if obj is None:
            return []
        return ["site", "identifier", "state", "used_on_list"]

    @admin.display(description="State")
    def state(self, obj: SharedSectionModel) -> str:
        """Published, changed since publishing, or not published."""
        repository = SectionRepository()
        section = repository.get_by_id(obj.pk)
        if section.published_tree is None:
            return "Not published: pages show nothing yet"
        if repository.has_unpublished_changes(section):
            return "Published, with unpublished changes"
        return "Published"

    @admin.display(description="Used on")
    def used_on(self, obj: SharedSectionModel) -> str:
        """How many pages and layouts place the section."""
        count = len(section_usages(obj.site_id, obj.identifier))
        return "Nowhere" if count == 0 else f"{count} page(s) or layout(s)"

    @admin.display(description="Used on")
    def used_on_list(self, obj: SharedSectionModel) -> str:
        """The pages and layouts that place the section."""
        usages = section_usages(obj.site_id, obj.identifier)
        if not usages:
            return "Nowhere yet"
        return format_html(
            "<ul>{}</ul>",
            format_html_join("", "<li>{}</li>", ((usage.label,) for usage in usages)),
        )

    @admin.display(description="MCMS Editor")
    def edit_with_mcms(self, obj: SharedSectionModel) -> str:
        """A button that opens the section in the MCMS editor."""
        url = reverse("mcms_editor:section_edit", kwargs={"section_id": obj.pk})
        return format_html('<a class="button" href="{}">Edit with MCMS</a>', url)

    def save_model(
        self,
        request: HttpRequest,
        obj: SharedSectionModel,
        form: ModelForm[Any],
        change: bool,
    ) -> None:
        """Create new sections with an empty, unpublished tree."""
        if not change:
            section = SectionRepository().create(
                site_id=obj.site_id, identifier=obj.identifier, name=obj.name
            )
            # The admin keeps using ``obj`` after saving (messages, redirects).
            obj.pk = section.id
            return
        super().save_model(request, obj, form, change)

    def get_deleted_objects(
        self, objs: Any, request: HttpRequest
    ) -> tuple[list[Any], dict[str, int], set[str], list[str]]:
        """
        Refuse to delete sections in use: Django lists them as protected.

        The confirmation page then says which pages and layouts place each
        section, and offers no delete button.
        """
        deleted, counts, permissions, protected = super().get_deleted_objects(
            objs, request
        )
        for section in objs:
            for usage in section_usages(section.site_id, section.identifier):
                protected.append(
                    f'Shared section "{section.name}" is used by {usage.label}'
                )
        return deleted, counts, permissions, protected
