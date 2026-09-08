# mcms_editor/urls.py

from django.urls import path

from .views import PageEditorView, perform_tree_operation


app_name = "mcms_editor"


urlpatterns = [
    path(
        "pages/<str:page_id>/edit/",
        PageEditorView.as_view(),
        name="page_edit",
    ),
    path(
        "tree/<str:page_id>/",
        perform_tree_operation,
        name="tree-operation",
    ),
]