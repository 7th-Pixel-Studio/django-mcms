"""Admin for MCMS pages: listing, creation, and a link to the visual editor."""

from __future__ import annotations

from typing import Any

from django.contrib import admin
from django.forms import ModelForm
from django.http import HttpRequest
from django.urls import reverse
from django.utils.html import format_html
from django.utils.safestring import SafeString

from mcms.pages.models.forms import FormSubmissionModel
from mcms.pages.models.pages import PageModel
from mcms.pages.models.redirects import RedirectModel
from mcms.pages.page import Page
from mcms.pages.repository import PageRepository
from mcms.render.tree import RenderTree
from mcms.sites.admin_base import SiteScopedModelAdmin


@admin.register(PageModel)
class PageAdmin(SiteScopedModelAdmin):
    """
    List and create pages. Content is edited in the MCMS editor.

    Editors only see pages of the sites they are assigned to.
    """

    list_display = ("title", "site", "path", "edit_with_mcms")
    list_filter = ("site",)
    readonly_fields = ("layout",)
    fieldsets = (
        (None, {"fields": ("site", "title", "identifier", "slug", "path", "layout")}),
        ("Search engines", {"fields": ("description", "language", "noindex")}),
    )

    @admin.display(description="MCMS Editor")
    def edit_with_mcms(self, obj: PageModel) -> SafeString:
        """Return a button linking to the page's visual editor."""
        url = reverse("mcms_editor:page_edit", kwargs={"page_id": obj.pk})
        return format_html('<a class="button" href="{}">Edit with MCMS</a>', url)

    def save_model(
        self, request: HttpRequest, obj: PageModel, form: ModelForm[Any], change: bool
    ) -> None:
        """Create new pages through the repository so they get a first version."""
        if not change:
            self.init_page(obj)
            return

        super().save_model(request, obj, form, change)

    def init_page(self, obj: PageModel) -> PageModel:
        """Store a new, empty draft page from the admin form's values."""
        page = Page(
            identifier=obj.identifier,
            title=obj.title,
            slug=obj.slug,
            path=obj.path,
            render_tree=RenderTree(),
            site_id=obj.site_id,
            description=obj.description,
            language=obj.language,
            noindex=obj.noindex,
        )
        _page, page_model = PageRepository().create(page=page)
        # The admin keeps using ``obj`` after saving (messages, redirects).
        obj.pk = page_model.pk
        return page_model


@admin.register(RedirectModel)
class RedirectAdmin(SiteScopedModelAdmin):
    """Redirects from old paths; created automatically when a page moves."""

    list_display = ("old_path", "new_path", "permanent", "site")
    list_filter = ("site", "permanent")
    search_fields = ("old_path", "new_path")


@admin.register(FormSubmissionModel)
class FormSubmissionAdmin(SiteScopedModelAdmin):
    """Submissions saved by the ``store`` form handler (read-only)."""

    list_display = ("form", "created_at", "page_path", "site")
    list_filter = ("site", "form")
    readonly_fields = ("site", "form", "page_path", "data", "created_at")

    def has_add_permission(self, request: HttpRequest) -> bool:
        """Submissions come from visitors only."""
        return False

    def has_change_permission(self, request: HttpRequest, obj: Any = None) -> bool:
        """Submissions are a record of what was sent: never edited."""
        return False
