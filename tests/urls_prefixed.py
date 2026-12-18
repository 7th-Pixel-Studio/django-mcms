"""A URLconf with MCMS under other prefixes than ``admin/`` (editor URL tests)."""

from __future__ import annotations

from django.contrib import admin
from django.urls import URLPattern, URLResolver, include, path

urlpatterns: list[URLPattern | URLResolver] = [
    path("cms/editor/", include("mcms.editor.urls")),
    path("cms/files/", include("mcms.files.urls")),
    path("backend/", admin.site.urls),
    path("", include("mcms.urls")),
]
