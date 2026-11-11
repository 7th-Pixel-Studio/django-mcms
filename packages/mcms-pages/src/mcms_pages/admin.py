from django.contrib import admin
from django.urls import reverse

from mcms_pages.models.pages import PageModel
from django.utils.html import format_html

from mcms_pages.repository import PageRepository
from mcms_pages.page import Page

from mcms_render import RenderTree

@admin.register(PageModel)
class PageAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "slug",
        "path",
        "edit_with_mcms",
    )

    readonly_fields = (
        "layout",
    )

    @admin.display(description="MCMS Editor")
    def edit_with_mcms(self, obj: PageModel) -> str:
        url = reverse(
            "mcms_editor:page_edit",
            kwargs={"page_id": obj.pk},
        )

        return format_html(
            '<a class="button" href="{}">Edit with MCMS</a>',
            url,
        )

    def save_model(self, request, obj: PageModel, form, change):
        if not change:
            self.init_page(obj)
            return

        super().save_model(request, obj, form, change)

    def init_page(self, obj: PageModel):
        repository: PageRepository = PageRepository()

        page: Page = Page(
            identifier=obj.identifier,
            title=obj.title,
            slug=obj.slug,
            path=obj.path,
            render_tree=RenderTree()
        )

        page, page_model = repository.create(page=page)
        return page_model
