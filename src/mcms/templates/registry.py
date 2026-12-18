"""
Template registry for MCMS.

This module provides the registry used to store and retrieve
``TemplateDefinition`` instances.

The registry builds on the generic ``Registry`` implementation provided
by ``mcms.core``. It therefore inherits the common registry behaviour
such as lookup and duplicate-identifier handling instead of
reimplementing those concerns here.
"""

from __future__ import annotations

from mcms.core.registry import Registry
from mcms.templates.definition import TemplateDefinition
from mcms.templates.validator import validate_template


class TemplateRegistry(Registry[TemplateDefinition]):
    """
    Registry containing MCMS template definitions.

    ``TemplateRegistry`` specializes the generic MCMS registry for
    ``TemplateDefinition`` objects. The template identifier is used as
    the registry key.

    Example:
        >>> registry = TemplateRegistry()
        >>> registry.register(template)
        >>> registry.get("product-card")
    """

    def register_template(self, template: TemplateDefinition) -> None:
        """
        Register a template definition.

        The template is validated first, then registered under its
        ``identifier``; registering an identifier twice raises the base
        ``Registry`` error.

        Args:
            template:
                The template definition to register.
        """
        validate_template(template)
        super().register(template.identifier, template)
