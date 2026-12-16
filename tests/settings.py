"""
Django settings used only by the test suite.

The tests run against the ``mcms`` package alone: the demo application is not
installed, so a test that passes here does not depend on demo code or demo data.

SQLite is used by default. Set ``MCMS_TEST_DATABASE=postgres`` (plus the
``POSTGRES_*`` variables below) to run the same tests against Postgres, as CI does.
"""

from __future__ import annotations

import os
import tempfile
from pathlib import Path
from typing import Any

# A fixed key is fine here: these settings never serve real traffic.
SECRET_KEY: str = "mcms-tests-only-not-secret"
DEBUG: bool = False
ALLOWED_HOSTS: list[str] = ["testserver", "localhost"]

INSTALLED_APPS: list[str] = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "mcms.core.apps.MCMSCoreConfig",
    "mcms.content.apps.MCMSContentConfig",
    "mcms.design.apps.MCMSDesignConfig",
    "mcms.components.apps.MCMSComponentsConfig",
    "mcms.render.apps.MCMSRenderConfig",
    "mcms.templates.apps.MCMSTemplatesConfig",
    "mcms.pages.apps.MCMSPagesConfig",
    "mcms.files.apps.MCMSFilesConfig",
    "mcms.data.apps.MCMSDataConfig",
    "mcms.editor.apps.MCMSEditorConfig",
    "mcms.plugins.apps.MCMSPluginsConfig",
    "mcms.layouts.apps.MCMSLayoutsConfig",
]

MIDDLEWARE: list[str] = [
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
]

ROOT_URLCONF: str = "tests.urls"

TEMPLATES: list[dict[str, Any]] = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

DATABASES: dict[str, dict[str, Any]]
if os.environ.get("MCMS_TEST_DATABASE") == "postgres":
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.environ.get("POSTGRES_DB", "mcms"),
            "USER": os.environ.get("POSTGRES_USER", "mcms"),
            "PASSWORD": os.environ.get("POSTGRES_PASSWORD", "mcms"),
            "HOST": os.environ.get("POSTGRES_HOST", "localhost"),
            "PORT": os.environ.get("POSTGRES_PORT", "5432"),
        }
    }
else:
    # An in-memory database: fast, and nothing is left behind after a run.
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": ":memory:",
        }
    }

DEFAULT_AUTO_FIELD: str = "django.db.models.BigAutoField"
USE_TZ: bool = True
TIME_ZONE: str = "UTC"
STATIC_URL: str = "static/"

# Files written by the files sub-package go to a throwaway folder, never the repo.
_TEST_MEDIA_ROOT: Path = Path(tempfile.mkdtemp(prefix="mcms-tests-"))
MCMS_FILES_STORAGE_ROOT: Path = _TEST_MEDIA_ROOT / "mcms"
MCMS_FILES_BASE_URL: str = "/media/mcms"
