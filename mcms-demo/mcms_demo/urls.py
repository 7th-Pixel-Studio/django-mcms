"""
URL configuration for mcms project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import include, path

from mcms_demo.views import receive_test_data

#: Every 404 of the project shows the site's "Page not found" page.
handler404 = "mcms.views.not_found"

urlpatterns = [
    ## =================================
    # Do NOT REMOVE / EDIT these urls
    path(
        "admin/editor/",
        include("mcms.editor.urls"),
    ),
    path(
        "admin/files/",
        include("mcms.files.urls"),
    ),
    path("admin/", admin.site.urls),
    ## =================================
    ## Editable/Removable URLs
    path(
        "test-data/",
        receive_test_data,
        name="receive_test_data",
    ),
    # Sign in and out for visitors (members-only pages send guests here:
    # LOGIN_URL, Django's default /accounts/login/).
    path("accounts/", include("django.contrib.auth.urls")),
    ## =================================
    # Last: every other path is an MCMS page (/demo/, /blog/, …), plus
    # /sitemap.xml and /robots.txt.
    path("", include("mcms.urls")),
]
