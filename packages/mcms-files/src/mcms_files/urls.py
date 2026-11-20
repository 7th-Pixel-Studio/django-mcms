from django.urls import path

from mcms_files.views.picker import FilePickerView, FilePickerUploadView


app_name = "mcms_files"

urlpatterns = [
    path(
        "picker/",
        FilePickerView.as_view(),
        name="file_picker",
    ),
    path(
        "picker/upload/",
        FilePickerUploadView.as_view(),
        name="file_picker_upload",
    ),
]
