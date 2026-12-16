from django import forms


class MultipleFileInput(forms.ClearableFileInput):
    """
    File input widget that allows selecting multiple files.
    """

    allow_multiple_selected = True


class MultipleFileField(forms.FileField):
    """
    File field that validates multiple uploaded files.
    """

    def clean(
        self,
        data,
        initial=None,
    ):
        """
        Validate each uploaded file individually.
        """
        single_file_clean = super().clean

        if isinstance(data, (list, tuple)):
            return [single_file_clean(file, initial) for file in data]

        return [
            single_file_clean(data, initial),
        ]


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
