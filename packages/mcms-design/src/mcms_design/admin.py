from pathlib import Path

from django.contrib import admin
from django.urls import reverse

from mcms_design.models.theme import ThemeModel
from django.utils.html import format_html

from mcms_design.repository import ThemeRepository
from mcms_design.theme import Theme

from mcms_design.serialization.importer import JSONImporter
from mcms_design.serialization.exporter import JSONExporter

@admin.register(ThemeModel)
class ThemeAdmin(admin.ModelAdmin):
    fields = (
        "identifier",
        "name",
        "description",
        "version",
        "author",
        "active"
    )
     
    list_display = (
        "name",
        "identifier",
        "version",
        "author",
        "edit_with_mcms",
    )

    @admin.display(description="MCMS Editor")
    def edit_with_mcms(self, obj: ThemeModel) -> str:
        url = reverse(
            "mcms_editor:theme_edit",
            kwargs={"theme_id": obj.pk},
        )

        return format_html(
            '<a class="button" href="{}">Edit with MCMS</a>',
            url,
        )

    def save_model(self, request, obj: ThemeModel, form, change):
            if not change:
                return self.init_theme(obj)
    
            return super().save_model(request, obj, form, change)
    
    def init_theme(self, obj: ThemeModel):

        from django.apps import apps

        design_config = apps.get_app_config(
            "mcms_design"
        )
        importer: JSONImporter = design_config.design_manager.importer
        exporter: JSONExporter = design_config.design_manager.exporter
        repository: ThemeRepository = ThemeRepository(importer=importer, exporter=exporter)

        DEFAULT_THEME_PATH = (
            Path(__file__).resolve().parent
            / "themes"
            / "default-theme.json"
        )
        

        default_theme = importer.import_file(DEFAULT_THEME_PATH)

        theme: Theme = Theme(
            identifier=obj.identifier,
            name=obj.name,
            description=obj.description,
            version=obj.version,
            author=obj.author,
            breakpoints=default_theme.breakpoints,
            tokens=default_theme.tokens,
            styles=default_theme.styles,
            metadata=default_theme.metadata,
            id=obj.id
        )

        theme, theme_model = repository.create(theme=theme)
        return theme_model