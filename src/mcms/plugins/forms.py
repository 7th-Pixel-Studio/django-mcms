from django import forms


class FileUploadForm(forms.Form):
    """
    Form for uploading files to MCMS.
    """

    upload = forms.FileField(
        label="Upload files",
        required=True,
        widget=forms.ClearableFileInput(
            attrs={
                "accept": "*.zip",
            },
        ),
    )
