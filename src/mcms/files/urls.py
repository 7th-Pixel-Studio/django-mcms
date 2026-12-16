from django.urls import path

from mcms.files.views.picker import FilePickerUploadView, FilePickerView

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
