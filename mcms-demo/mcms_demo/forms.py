from django import forms

from mcms.files.enums import FileCategory
from mcms.files.widgets.picker import FilePickerWidget

from .models import Destination


class DestinationForm(forms.ModelForm):
    class Meta:
        model = Destination
        fields = "__all__"

        widgets = {
            "image": FilePickerWidget(
                category=FileCategory.IMAGE.value,
            ),
        }
