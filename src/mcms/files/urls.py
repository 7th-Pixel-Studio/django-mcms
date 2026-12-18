"""URLs of the file picker (include them under ``admin/files/``)."""

from __future__ import annotations

from django.urls import URLPattern, path

from mcms.files.views.picker import FilePickerUploadView, FilePickerView

app_name = "mcms_files"

urlpatterns: list[URLPattern] = [
    path("picker/", FilePickerView.as_view(), name="file_picker"),
    path("picker/upload/", FilePickerUploadView.as_view(), name="file_picker_upload"),
]
