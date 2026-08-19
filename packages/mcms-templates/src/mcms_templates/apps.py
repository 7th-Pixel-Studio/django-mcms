"""
Django application configuration for MCMS Templates.

The Django application provides framework integration for the
mcms_templates package. The template domain itself remains independent
of Django.
"""

from django.apps import AppConfig
from mcms_templates.registry import TemplateRegistry
from mcms_templates.builtin import register_builtin_templates


class MCMSTemplatesConfig(AppConfig):
    """
    Django application configuration for the MCMS Templates package.

    This configuration intentionally contains only Django-specific
    integration concerns. Template definitions, registries,
    serialization, validation, and render-tree operations remain part
    of the framework-independent package.
    """

    default_auto_field = "django.db.models.BigAutoField"
    name = "mcms_templates"
    verbose_name = "MCMS Templates"

    def ready(self):
        self.template_registry = TemplateRegistry()
        register_builtin_templates(self.template_registry)
