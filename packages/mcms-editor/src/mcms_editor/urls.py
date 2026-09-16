# mcms_editor/urls.py

from django.urls import path

from .views import PageEditorView, ThemeEditorView, perform_tree_operation, perform_theme_operation


app_name = "mcms_editor"


urlpatterns = [
    path(
        "pages/<str:page_id>/edit/",
        PageEditorView.as_view(),
        name="page_edit",
    ),
    path(
        "themes/<str:theme_id>/edit/",
        ThemeEditorView.as_view(),
        name="theme_edit",
    ),
    path(
        "tree/<str:page_id>/",
        perform_tree_operation,
        name="tree-operation",
    ),
    path(
        "theme/<str:theme_id>/",
        perform_theme_operation,
        name="theme-operation",
    ),
]