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
from django.urls import path, include

from mcms.views import home, demo, test, demotest, receive_test_data
urlpatterns = [
    ## =================================
    # Do NOT REMOVE / EDIT these urls
    path(
        "admin/editor/",
        include("mcms_editor.urls"),
    ),
    path(
        "admin/files/",
        include("mcms_files.urls"),
    ),
    path('admin/', admin.site.urls),
    ## =================================

    ## Editable/Removable URLs 
    path("demo/", demo, name="demo"),
    path("demotest/", demotest, name="demotest"),
    path("test/", test, name="test"),
    path(
        "test-data/",
        receive_test_data,
        name="receive_test_data",
    ),
]
