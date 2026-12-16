"""
Public URLs of MCMS. Include them **last**::

    urlpatterns = [
        path("admin/editor/", include("mcms.editor.urls")),
        path("admin/files/", include("mcms.files.urls")),
        path("admin/", admin.site.urls),
        # ... your own URLs ...
        path("", include("mcms.urls")),
    ]
"""

from __future__ import annotations

from django.urls import URLPattern, path, re_path

from mcms import views

urlpatterns: list[URLPattern] = [
    path("sitemap.xml", views.sitemap, name="mcms-sitemap"),
    path("robots.txt", views.robots, name="mcms-robots"),
    path("forms/<slug:handler>/", views.submit_form, name="mcms-form"),
    # Every other path: a published page, a redirect, or 404.
    re_path(r"^.*$", views.page, name="mcms-page"),
]
