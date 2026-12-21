"""URLs of the editor pages (GET) and the endpoints their JavaScript calls (POST)."""

from django.urls import path

from mcms.editor.views import (
    LayoutEditorView,
    PageEditorView,
    SectionEditorView,
    ThemeEditorView,
    perform_layout_operation,
    perform_section_operation,
    perform_theme_operation,
    perform_tree_operation,
)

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
        "layouts/<str:layout_id>/edit/",
        LayoutEditorView.as_view(),
        name="layout_edit",
    ),
    path(
        "sections/<str:section_id>/edit/",
        SectionEditorView.as_view(),
        name="section_edit",
    ),
    path(
        "section/<str:section_id>/",
        perform_section_operation,
        name="section-operation",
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
    path(
        "layout/<str:layout_id>/",
        perform_layout_operation,
        name="layout-operation",
    ),
]
