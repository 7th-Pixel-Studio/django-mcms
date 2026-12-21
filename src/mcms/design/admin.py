"""
Admin for themes: create (from the default theme or a clone), open in the
editor, export as a JSON file and import one (M9).
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any
from urllib.parse import urlencode
from uuid import UUID

from django import forms
from django.contrib import admin, messages
from django.core.exceptions import PermissionDenied
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.template.response import TemplateResponse
from django.urls import URLPattern, path, reverse
from django.utils.html import format_html

from mcms.design.models.theme import ThemeModel
from mcms.design.repository import ThemeRepository
from mcms.design.theme import Theme
from mcms.design.transfer import (
    MAX_THEME_FILE_BYTES,
    OnConflict,
    ThemeExistsError,
    ThemeImportError,
    file_identifier,
    import_theme,
    read_theme_file,
    theme_file_name,
    theme_file_text,
)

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
        labels = {"active": "Active (default theme)"}
        help_texts = {
            "active": (
                "The theme of every site that has no theme of its own in Site "
                "settings. Only one theme is active: ticking this one unticks "
                "the others."
            )
        }


class ThemeImportForm(forms.Form):
    """
    Import a theme file. The first post sends the file; when its identifier
    is taken, the form comes back with the file's text (``theme_text``) and asks
    whether to replace the theme or import a copy.
    """

    upload = forms.FileField(
        label="Theme file",
        required=False,
        help_text="A theme's .json file, as exported by MCMS.",
        widget=forms.ClearableFileInput(attrs={"accept": ".json,application/json"}),
    )
    # Not "data": that is the form's own attribute (the posted values).
    theme_text = forms.CharField(required=False, widget=forms.HiddenInput())
    on_conflict = forms.ChoiceField(
        label="A theme with this identifier exists",
        required=False,
        choices=[
            (
                OnConflict.REPLACE.value,
                "Replace it (it keeps its sites and whether it is active)",
            ),
            (OnConflict.COPY.value, "Import a copy under another identifier"),
        ],
        widget=forms.RadioSelect,
    )
    copy_identifier = forms.CharField(
        label="Identifier of the copy", required=False, max_length=100
    )
    copy_name = forms.CharField(
        label="Name of the copy", required=False, max_length=200
    )

    def clean(self) -> dict[str, Any]:
        """Require a file the first time (or its text afterwards)."""
        cleaned: dict[str, Any] = super().clean() or {}
        upload = cleaned.get("upload")
        if upload is None and not cleaned.get("theme_text"):
            raise forms.ValidationError("Choose a theme file (.json).")
        if upload is not None and upload.size > MAX_THEME_FILE_BYTES:
            raise forms.ValidationError("The file is too large for a theme file.")
        return cleaned

    def text(self) -> str | bytes:
        """The file's contents: the upload, or the text sent back."""
        upload = self.cleaned_data.get("upload")
        if upload is not None:
            raw: bytes = upload.read(MAX_THEME_FILE_BYTES + 1)
            return raw
        return str(self.cleaned_data.get("theme_text") or "")


@admin.register(ThemeModel)
class ThemeAdmin(_ModelAdmin):
    """Admin for themes: create from the default theme or a clone, open in the editor."""

    form = ThemeForm
    fields = ("identifier", "name", "description", "version", "author", "active")

    list_display = (
        "name",
        "identifier",
        "is_active",
        "used_by_sites",
        "version",
        "author",
        "edit_with_mcms",
    )

    @admin.display(description="Active (default)", boolean=True, ordering="active")
    def is_active(self, obj: ThemeModel) -> bool:
        """Whether the theme is the installation's active theme."""
        return bool(obj.active)

    @admin.display(description="Chosen by sites")
    def used_by_sites(self, obj: ThemeModel) -> str:
        """The sites whose Site settings choose this theme."""
        # Reverse relation of SiteSettings.theme (mcms.sites), read by name:
        # design is a lower layer than sites and does not import it.
        related: Any = getattr(obj, "mcms_sites", None)
        if related is None:
            return "—"
        names = sorted(str(settings.site) for settings in related.all())
        return ", ".join(names) or "—"

    @admin.display(description="MCMS Editor")
    def edit_with_mcms(self, obj: ThemeModel) -> str:
        """Links to edit the theme in the MCMS editor and to clone it."""
        url_edit = reverse(
            "mcms_editor:theme_edit",
            kwargs={"theme_id": obj.pk},
        )
        url_clone = reverse("admin:mcms_design_thememodel_add")
        url_clone = f"{url_clone}?{urlencode({'clone_from': str(obj.pk)})}"

        url_export = reverse("admin:mcms_design_thememodel_export", args=[obj.pk])

        return format_html(
            '<ul><li><a class="button" href="{}">Edit with MCMS</a></li>'
            '<li><a class="button" href="{}">Clone</a></li>'
            '<li><a class="button" href="{}" download>Export</a></li></ul>',
            url_edit,
            url_clone,
            url_export,
        )

    # --- Export and import (M9) ------------------------------------------------

    def get_urls(self) -> list[URLPattern]:
        """Add the import page and each theme's export before the admin's URLs."""
        urls: list[URLPattern] = [
            path(
                "import/",
                self.admin_site.admin_view(self.import_view),
                name="mcms_design_thememodel_import",
            ),
            path(
                "<path:object_id>/export/",
                self.admin_site.admin_view(self.export_view),
                name="mcms_design_thememodel_export",
            ),
            *super().get_urls(),
        ]
        return urls

    def _may_transfer(self, request: HttpRequest) -> bool:
        """Export and import need the add and change permissions on themes."""
        return bool(
            self.has_add_permission(request) and self.has_change_permission(request)
        )

    def changelist_view(
        self, request: HttpRequest, extra_context: dict[str, Any] | None = None
    ) -> HttpResponse:
        """The list, with **Import theme** for those who may import."""
        context = {"may_import": self._may_transfer(request), **(extra_context or {})}
        response: HttpResponse = super().changelist_view(request, context)
        return response

    def export_view(self, request: HttpRequest, object_id: str) -> HttpResponse:
        """Download theme ``object_id`` as ``<identifier>.json``."""
        if not self._may_transfer(request):
            raise PermissionDenied
        try:
            theme_id = UUID(object_id)
        except ValueError as error:
            raise PermissionDenied from error
        get_object_or_404(ThemeModel, pk=theme_id)
        repository = self._repository()
        theme = repository.get_by_id(theme_id=theme_id)
        response = HttpResponse(
            theme_file_text(theme, repository),
            content_type="application/json; charset=utf-8",
        )
        response["Content-Disposition"] = (
            f'attachment; filename="{theme_file_name(theme)}"'
        )
        return response

    def import_view(self, request: HttpRequest) -> HttpResponse:
        """Import a theme file; ask what to do when its identifier is taken."""
        if not self._may_transfer(request):
            raise PermissionDenied
        form = ThemeImportForm(request.POST or None, request.FILES or None)
        context: dict[str, Any] = {
            **self.admin_site.each_context(request),
            "opts": self.model._meta,
            "title": "Import a theme",
            "problems": [],
            "error": "",
            "conflict": "",
        }
        if request.method == "POST" and form.is_valid():
            text = form.text()
            identifier = ""
            try:
                data = read_theme_file(text)
                identifier = file_identifier(data)
                choice = form.cleaned_data.get("on_conflict") or OnConflict.REFUSE
                result = import_theme(
                    data,
                    self._repository(),
                    on_conflict=OnConflict(choice),
                    copy_identifier=form.cleaned_data.get("copy_identifier") or "",
                    copy_name=form.cleaned_data.get("copy_name") or "",
                )
            except ThemeExistsError as conflict:
                context["conflict"] = conflict.identifier
                form = self._conflict_form(text, conflict.identifier)
            except ThemeImportError as failure:
                context["error"] = str(failure)
                context["problems"] = failure.problems
                if form.cleaned_data.get("on_conflict"):
                    # A bad copy identifier: ask again, keeping the file.
                    context["conflict"] = identifier
                    form = self._conflict_form(text, identifier, form.cleaned_data)
            else:
                verb = "replaced" if result.replaced else "imported"
                self.message_user(
                    request,
                    f"The theme {result.theme.name} ({result.theme.identifier}) is "
                    f"{verb}.",
                    messages.SUCCESS,
                )
                return redirect("admin:mcms_design_thememodel_changelist")
        context["form"] = form
        return TemplateResponse(
            request, "admin/mcms_design/thememodel/import.html", context
        )

    @staticmethod
    def _conflict_form(
        text: str | bytes,
        identifier: str,
        previous: dict[str, Any] | None = None,
    ) -> ThemeImportForm:
        """The form that asks to replace or copy, carrying the file's text."""
        content = text.decode("utf-8") if isinstance(text, bytes) else text
        previous = previous or {}
        return ThemeImportForm(
            initial={
                "theme_text": content,
                "on_conflict": previous.get("on_conflict") or OnConflict.REPLACE.value,
                "copy_identifier": previous.get("copy_identifier")
                or f"{identifier}-copy",
                "copy_name": previous.get("copy_name") or "",
            }
        )

    def save_model(
        self,
        request: HttpRequest,
        obj: ThemeModel,
        form: forms.ModelForm[Any],
        change: bool,
    ) -> None:
        """
        Create new themes from a clone or the default theme; save edits as usual.

        Ticking **Active** makes this the only active theme (C71): before,
        every ticked theme stayed active and the first one found was used.
        """
        if change:
            super().save_model(request, obj, form, change)
        else:
            clone_from = request.GET.get("clone_from") or form.cleaned_data.get(
                "clone_from"
            )
            if clone_from:
                self.clone_theme(str(clone_from), obj)
            else:
                # Before M4c this was called with an extra argument and failed.
                self.init_theme(obj)
        if form.cleaned_data.get("active"):
            self._repository().set_active(obj.id)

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
            effects=source.effects,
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
