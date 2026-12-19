"""Forms for uploading files in the admin."""

from __future__ import annotations

from typing import Any

from django import forms

from mcms.files.exceptions import InvalidFileError
from mcms.files.validation import validate_upload


class MultipleFileInput(forms.ClearableFileInput):
    """
    File input widget that allows selecting multiple files.
    """

    allow_multiple_selected = True


class MultipleFileField(forms.FileField):
    """
    File field that validates multiple uploaded files.
    """

    def clean(self, data: Any, initial: Any = None) -> list[Any]:
        """
        Validate each uploaded file individually.

        Every file is checked (type, size) before any is stored, and all
        problems are reported together, each naming its file. If any file is
        refused, none is stored.
        """
        single_file_clean = super().clean

        files = data if isinstance(data, (list, tuple)) else [data]
        cleaned = [single_file_clean(file, initial) for file in files]

        # Reject disallowed types and oversized files before anything is stored.
        errors: list[forms.ValidationError] = []
        for file in cleaned:
            try:
                validate_upload(file)
            except InvalidFileError as error:
                errors.append(forms.ValidationError(str(error)))
        if errors:
            raise forms.ValidationError(errors)

        return cleaned


class FileUploadForm(forms.Form):
    """
    Form for uploading files to MCMS.
    """

    upload = MultipleFileField(
        label="Upload files",
        required=True,
        widget=MultipleFileInput(
            attrs={
                "accept": "*/*",
            },
        ),
    )
