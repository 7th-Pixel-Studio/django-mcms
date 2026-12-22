"""
The Django apps that make up MCMS, in the order they must be installed.

Add them to a project's settings in one line::

    from mcms.installed_apps import MCMS_APPS

    INSTALLED_APPS = [
        "django.contrib.admin",
        "django.contrib.auth",
        "django.contrib.contenttypes",
        "django.contrib.sessions",
        "django.contrib.messages",
        "django.contrib.staticfiles",
        "django.contrib.sites",  # required: pages and layouts belong to a site
        *MCMS_APPS,
        # your own apps
    ]

Also set ``SITE_ID = 1`` for a single site, or leave it unset and create one
Django ``Site`` per domain to serve several sites (see ADR-017).

This module imports nothing from Django, so settings files can import it.
"""

from __future__ import annotations

from typing import Final

#: MCMS apps, lower layers first; the runtime app ``mcms`` comes last.
MCMS_APPS: Final[tuple[str, ...]] = (
    "mcms.core.apps.MCMSCoreConfig",
    "mcms.content.apps.MCMSContentConfig",
    "mcms.design.apps.MCMSDesignConfig",
    "mcms.components.apps.MCMSComponentsConfig",
    "mcms.render.apps.MCMSRenderConfig",
    "mcms.templates.apps.MCMSTemplatesConfig",
    "mcms.sites.apps.MCMSSitesConfig",
    "mcms.pages.apps.MCMSPagesConfig",
    "mcms.files.apps.MCMSFilesConfig",
    "mcms.data.apps.MCMSDataConfig",
    "mcms.editor.apps.MCMSEditorConfig",
    "mcms.plugins.apps.MCMSPluginsConfig",
    "mcms.layouts.apps.MCMSLayoutsConfig",
    "mcms.sections.apps.MCMSSectionsConfig",
    "mcms.menus.apps.MCMSMenusConfig",
    "mcms.themestore.apps.MCMSThemeStoreConfig",
    "mcms.apps.MCMSConfig",
)
