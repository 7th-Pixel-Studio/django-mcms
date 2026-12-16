from django import forms


class FilePickerWidget(forms.TextInput):
    """
    Text input with an associated MCMS File Picker button.
    """

    template_name = "mcms_files/widgets/file_picker.html"

    def __init__(
        self,
        *,
        category: str | None = None,
        attrs: dict[str, str] | None = None,
    ) -> None:
        self.category = category

        super().__init__(attrs)

    def get_context(
        self,
        name: str,
        value: str | None,
        attrs: dict[str, str],
    ) -> dict:
        context = super().get_context(name, value, attrs)

        context["widget"]["category"] = self.category

        return context

    class Media:
        css = {
            "all": ("mcms_files/picker.css", "mcms_files/file_picker.css"),
        }
        js = (
            "mcms_files/picker.js",
            "mcms_files/file_picker.js",
        )
