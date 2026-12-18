"""
Django application configuration for MCMS Templates.

The Django application provides framework integration for the
mcms.templates package. The template domain itself remains independent
of Django.
"""

from __future__ import annotations

from django.apps import AppConfig

from mcms.templates.builtin import register_builtin_templates
from mcms.templates.registry import TemplateRegistry


class MCMSTemplatesConfig(AppConfig):
    """
    Django application configuration for the MCMS Templates package.

    This configuration intentionally contains only Django-specific
    integration concerns. Template definitions, registries,
    serialization, validation, and render-tree operations remain part
    of the framework-independent package.
    """

    default_auto_field = "django.db.models.BigAutoField"
    name = "mcms.templates"
    label = "mcms_templates"
    verbose_name = "MCMS Templates"

    def ready(self) -> None:
        """Create the template registry with the built-in templates."""
        self.template_registry = TemplateRegistry()
        register_builtin_templates(self.template_registry)
