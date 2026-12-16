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

from mcms_demo.views import published_page, receive_test_data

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
    path("demo/", published_page, name="demo"),
    path("minimal/", published_page, name="minimal"),
    path("blog/", published_page, name="blog"),
    path("tech/", published_page, name="tech"),
    path(
        "test-data/",
        receive_test_data,
        name="receive_test_data",
    ),
]
