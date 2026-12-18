"""Admin for themes: create (from the default theme or a clone) and open in the editor."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any
from urllib.parse import urlencode
from uuid import UUID

from django import forms
from django.contrib import admin
from django.http import HttpRequest
from django.urls import reverse
from django.utils.html import format_html

from mcms.design.models.theme import ThemeModel
from mcms.design.repository import ThemeRepository
from mcms.design.theme import Theme

#: The theme new themes start from.
DEFAULT_THEME_PATH = Path(__file__).resolve().parent / "themes" / "default-theme.json"


if TYPE_CHECKING:
    _ThemeFormBase = forms.ModelForm[ThemeModel]
    _ModelAdmin = admin.ModelAdmin[ThemeModel]
else:
    # Only subscriptable for the type checker.
    _ThemeFormBase = forms.ModelForm
    _ModelAdmin = admin.ModelAdmin


class ThemeForm(_ThemeFormBase):
    """Admin form for themes; ``clone_from`` copies another theme."""

    clone_from = forms.UUIDField(
        required=False,
        widget=forms.HiddenInput(),
    )

    class Meta:
        """Model options."""

        model = ThemeModel
        # The fields the admin shows (ThemeAdmin.fields); the theme data itself
        # is created from the default theme or a clone, never typed in.
        fields = ("identifier", "name", "description", "version", "author", "active")


@admin.register(ThemeModel)
class ThemeAdmin(_ModelAdmin):
    """Admin for themes: create from the default theme or a clone, open in the editor."""

    fields = ("identifier", "name", "description", "version", "author", "active")

    list_display = (
        "name",
        "identifier",
        "version",
        "author",
        "edit_with_mcms",
    )

    @admin.display(description="MCMS Editor")
    def edit_with_mcms(self, obj: ThemeModel) -> str:
        """Links to edit the theme in the MCMS editor and to clone it."""
        url_edit = reverse(
            "mcms_editor:theme_edit",
            kwargs={"theme_id": obj.pk},
        )
        url_clone = reverse("admin:mcms_design_thememodel_add")
        url_clone = f"{url_clone}?{urlencode({'clone_from': str(obj.pk)})}"

        return format_html(
            '<ul><li><a class="button" href="{}">Edit with MCMS</a></li><li><a class="button" href="{}">Clone</a></li></ul>',
            url_edit,
            url_clone,
        )

    def save_model(
        self,
        request: HttpRequest,
        obj: ThemeModel,
        form: forms.ModelForm[Any],
        change: bool,
    ) -> None:
        """Create new themes from a clone or the default theme; save edits as usual."""
        if change:
            super().save_model(request, obj, form, change)
            return
        clone_from = request.GET.get("clone_from") or form.cleaned_data.get(
            "clone_from"
        )
        if clone_from:
            self.clone_theme(str(clone_from), obj)
        else:
            # Before M4c this was called with an extra argument and failed.
            self.init_theme(obj)

    @staticmethod
    def _repository() -> ThemeRepository:
        from mcms.design.runtime import get_design_manager

        manager = get_design_manager()
        return ThemeRepository(importer=manager.importer, exporter=manager.exporter)

    def clone_theme(self, clone_id: str, obj: ThemeModel) -> ThemeModel:
        """Create ``obj`` as a copy of theme ``clone_id`` (with its own name)."""
        repository = self._repository()
        cloned_theme = repository.get_by_id(theme_id=UUID(clone_id))
        _theme, theme_model = repository.create(self._theme_from(obj, cloned_theme))
        return theme_model

    def init_theme(self, obj: ThemeModel) -> ThemeModel:
        """Create ``obj`` from the default theme (with its own name)."""
        from mcms.design.runtime import get_design_manager

        default_theme = get_design_manager().importer.import_file(DEFAULT_THEME_PATH)
        _theme, theme_model = self._repository().create(
            self._theme_from(obj, default_theme)
        )
        return theme_model

    @staticmethod
    def _theme_from(obj: ThemeModel, source: Theme) -> Theme:
        """Return ``source``'s design with ``obj``'s identity and description."""
        return Theme(
            identifier=obj.identifier,
            name=obj.name,
            description=obj.description,
            version=obj.version,
            author=obj.author,
            id=obj.id,
            breakpoints=source.breakpoints,
            tokens=source.tokens,
            styles=source.styles,
            metadata=source.metadata,
            animations=source.animations,
        )

    def get_changeform_initial_data(
        self,
        request: HttpRequest,
    ) -> dict[str, str | list[str]]:
        """Return the form's initial data, with ``clone_from`` from the URL."""
        initial = super().get_changeform_initial_data(request)

        clone_pk = request.GET.get("clone_from")

        if clone_pk:
            initial["clone_from"] = clone_pk

        return initial
