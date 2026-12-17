"""The admin form for uploading a plugin ZIP."""

from __future__ import annotations

from typing import Any

from django import forms
from django.core.files.uploadedfile import UploadedFile

from mcms.plugins import settings as plugin_settings

#: What a superuser must accept before uploading a plugin.
RISK_STATEMENT = (
    "I understand that an uploaded plugin is not reviewed by 7th Pixel Studio: "
    "its scripts run on every page of the site once it is turned on, and I "
    "install it at my own risk."
)


class FileUploadForm(forms.Form):
    """Upload a plugin ZIP, accepting the risk."""

    upload = forms.FileField(
        label="Plugin ZIP",
        required=True,
        widget=forms.ClearableFileInput(attrs={"accept": ".zip,application/zip"}),
    )

    understand = forms.BooleanField(label=RISK_STATEMENT, required=True)

    def clean_upload(self) -> UploadedFile[Any]:
        """Accept only a ``.zip`` file within ``MCMS_PLUGINS_MAX_UPLOAD_SIZE``."""
        upload: UploadedFile[Any] = self.cleaned_data["upload"]
        if not (upload.name or "").lower().endswith(".zip"):
            raise forms.ValidationError("Choose a .zip file.")
        limit = plugin_settings.max_upload_size()
        if upload.size is not None and upload.size > limit:
            raise forms.ValidationError(
                f"The file is larger than {limit // (1024 * 1024)} MiB."
            )
        return upload
