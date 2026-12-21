"""Forms for uploading files in the admin."""

from __future__ import annotations

from typing import Any

from django import forms

from mcms.files.exceptions import InvalidFileError
from mcms.files.folders import normalize_folder
from mcms.files.validation import validate_upload

#: Longest alt text: a sentence or two, as screen readers read it in one go.
MAX_ALT_TEXT_LENGTH = 500


class FolderField(forms.CharField):
    """A folder path (``blog/2026``), tidied; empty for the top level."""

    def __init__(self, **kwargs: Any) -> None:
        """A text field, not required, with a hint."""
        kwargs.setdefault("required", False)
        kwargs.setdefault("label", "Folder")
        kwargs.setdefault(
            "help_text", "For example blog/2026. Empty for the top level."
        )
        super().__init__(**kwargs)

    def clean(self, value: Any) -> str:
        """Return the tidied path; refuse names that are not allowed."""
        text = super().clean(value) or ""
        try:
            return normalize_folder(str(text))
        except InvalidFileError as error:
            raise forms.ValidationError(str(error)) from error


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

    folder = FolderField(widget=forms.TextInput(attrs={"list": "mcms-file-folders"}))


class FileDetailsForm(forms.Form):
    """A file's details that can be changed: alt text, folder and focal point."""

    alt_text = forms.CharField(
        label="Alt text",
        required=False,
        max_length=MAX_ALT_TEXT_LENGTH,
        widget=forms.Textarea(attrs={"rows": 3}),
        help_text=(
            "What the image shows, for people who cannot see it. Used where the "
            "image is placed without alt text of its own. Leave it empty for "
            "decorative images."
        ),
    )
    folder = FolderField(widget=forms.TextInput(attrs={"list": "mcms-file-folders"}))
    focal_x = forms.IntegerField(
        label="Focal point, from the left (%)", min_value=0, max_value=100
    )
    focal_y = forms.IntegerField(
        label="Focal point, from the top (%)", min_value=0, max_value=100
    )

    def clean_alt_text(self) -> str:
        """One line: line breaks become spaces."""
        return " ".join(str(self.cleaned_data.get("alt_text") or "").split())


class MoveToFolderForm(forms.Form):
    """The folder chosen for the selected files."""

    folder = FolderField()
