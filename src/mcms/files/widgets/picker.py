"""A form widget: a text input with the MCMS file picker."""

from __future__ import annotations

from typing import Any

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
        """Create the widget; ``category`` limits the picker (``"image"``…)."""
        self.category = category

        super().__init__(attrs)

    def get_context(
        self,
        name: str,
        value: str | None,
        attrs: dict[str, Any] | None,
    ) -> dict[str, Any]:
        """Add the picker's category to the widget's template context."""
        context = super().get_context(name, value, attrs)

        context["widget"]["category"] = self.category

        return context

    class Media:
        """The picker's styles and scripts."""

        css = {
            "all": ("mcms_files/picker.css", "mcms_files/file_picker.css"),
        }
        js = (
            "mcms_files/picker.js",
            "mcms_files/file_picker.js",
        )
