from pathlib import Path
from uuid import UUID
from urllib.parse import urlencode

from django.contrib import admin
from django.urls import reverse
from django.http import HttpRequest

from mcms_design.models.theme import ThemeModel
from django.utils.html import format_html

from mcms_design.repository import ThemeRepository
from mcms_design.theme import Theme

from mcms_design.serialization.importer import JSONImporter
from mcms_design.serialization.exporter import JSONExporter

from django import forms


class ThemeForm(forms.ModelForm):
    clone_from = forms.UUIDField(
        required=False,
        widget=forms.HiddenInput(),
    )

    class Meta:
        model = ThemeModel
        fields = "__all__"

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
        url_edit = reverse(
            "mcms_editor:theme_edit",
            kwargs={"theme_id": obj.pk},
        )
        url_clone = reverse(
            "admin:mcms_design_thememodel_add"
        )
        url_clone = f"{url_clone}?{urlencode({'clone_from': str(obj.pk)})}"

        return format_html(
            '<ul><li><a class="button" href="{}">Edit with MCMS</a></li><li><a class="button" href="{}">Clone</a></li></ul>',
            url_edit,
            url_clone
        )

    def save_model(self, request, obj: ThemeModel, form, change):
            if not change:
                clone_from = request.GET.get("clone_from")

                if clone_from:
                    return self.clone_theme(clone_from, obj)
                else:
                    return self.init_theme(clone_from, obj)
    
            return super().save_model(request, obj, form, change)

    def clone_theme(self, clone_id: str, obj: ThemeModel):
        from django.apps import apps
        
        design_config = apps.get_app_config(
            "mcms_design"
        )
        importer: JSONImporter = design_config.design_manager.importer
        exporter: JSONExporter = design_config.design_manager.exporter
        repository: ThemeRepository = ThemeRepository(importer=importer, exporter=exporter)

        cloned_theme = repository.get_by_id(theme_id=UUID(clone_id))

        new_theme = Theme(
            identifier=obj.identifier,
            name=obj.name,
            description=obj.description,
            version=obj.version,
            author=obj.author,
            id=obj.id,
            breakpoints=cloned_theme.breakpoints,
            tokens=cloned_theme.tokens,
            styles=cloned_theme.styles,
            metadata=cloned_theme.metadata,
        )

        theme, theme_model = repository.create(new_theme)
        return theme_model

    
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

    def get_changeform_initial_data(
        self,
        request: HttpRequest,
    ) -> dict[str, object]:
        initial = super().get_changeform_initial_data(request)

        clone_pk = request.GET.get("clone_from")

        if clone_pk:
            initial['clone_from'] = clone_pk

        return initial