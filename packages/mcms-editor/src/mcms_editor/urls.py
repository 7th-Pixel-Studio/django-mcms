# mcms_editor/urls.py

from django.urls import path

from .views import PageEditorView


app_name = "mcms_editor"


urlpatterns = [
    path(
        "pages/<str:page_id>/edit/",
        PageEditorView.as_view(),
        name="page_edit",
    ),
]