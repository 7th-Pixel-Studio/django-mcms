"""Admin for per-site MCMS settings. Superusers only."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from django import forms
from django.apps import apps
from django.contrib import admin
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.http import HttpRequest

from mcms.sites.models import SiteSettings

if TYPE_CHECKING:
    _ModelAdmin = admin.ModelAdmin[SiteSettings]
    _SiteSettingsFormBase = forms.ModelForm[SiteSettings]
else:
    # Django's classes are generic only for the type checker (django-stubs).
    _ModelAdmin = admin.ModelAdmin
    _SiteSettingsFormBase = forms.ModelForm


def _page_choices(site_id: int | None, current: str) -> list[tuple[str, str]]:
    """
    Return the choices for the 404 page: the site's pages without parameters.

    Pages are a higher layer than sites, so the page model is looked up by
    name, and only when ``mcms.pages`` is installed; without it, the field
    offers the default page and the current value only.
    """
    choices: list[tuple[str, str]] = [("", "MCMS default page")]
    if site_id is not None:
        try:
            page_model: Any = apps.get_model("mcms_pages", "PageModel")
        except LookupError:
            page_model = None
        if page_model is not None:
            pages = page_model.objects.filter(site_id=site_id).order_by("path")
            choices += [
                (page.path, f"{page.title} ({page.path})")
                for page in pages
                if "<" not in page.path
            ]
    if current and current not in {value for value, _label in choices}:
        choices.append((current, f"{current} (no page at this path)"))
    return choices


class SiteSettingsForm(_SiteSettingsFormBase):
    """The site settings form: the 404 page is chosen from the site's pages."""

    class Meta:
        """All fields; the 404 page as a list of the site's pages."""

        model = SiteSettings
        fields = ("site", "theme", "editors", "not_found_path", "form_notify_emails")

    def clean_form_notify_emails(self) -> str:
        """Refuse addresses that are not e-mail addresses, naming them."""
        text = str(self.cleaned_data.get("form_notify_emails") or "")
        parts = [p.strip() for p in text.replace(",", "\n").splitlines() if p.strip()]
        wrong = []
        for part in parts:
            try:
                validate_email(part)
            except ValidationError:
                wrong.append(part)
        if wrong:
            raise ValidationError("Not an e-mail address: " + ", ".join(wrong) + ".")
        return "\n".join(parts)

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        """Offer the pages of the settings' site for the 404 page."""
        super().__init__(*args, **kwargs)
        site_id = self.instance.site_id if self.instance.pk else None
        self.fields["not_found_path"].widget = forms.Select(
            choices=_page_choices(site_id, self.instance.not_found_path or "")
        )
        if site_id is None:
            self.fields[
                "not_found_path"
            ].help_text += (
                " Save first: the site's pages are listed once the site is chosen."
            )


def _is_superuser(request: HttpRequest) -> bool:
    return bool(request.user.is_active and request.user.is_superuser)


@admin.register(SiteSettings)
class SiteSettingsAdmin(_ModelAdmin):
    """
    Choose each site's theme and editors.

    Only superusers manage this: it decides who may edit which site.
    """

    form = SiteSettingsForm
    list_display = ("site", "theme", "not_found_path")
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
