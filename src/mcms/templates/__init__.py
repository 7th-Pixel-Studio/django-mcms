"""
MCMS Templates.

Provides reusable template definitions built on top of the existing
MCMS RenderTree architecture.
"""

from mcms.templates.definition import TemplateDefinition
from mcms.templates.enums import TemplateKind
from mcms.templates.exceptions import TemplateValidationError
from mcms.templates.registry import TemplateRegistry
from mcms.templates.serialization import TemplateSerializer
from mcms.templates.validator import validate_template

__all__ = [
    "TemplateKind",
    "TemplateDefinition",
    "TemplateRegistry",
    "validate_template",
    "TemplateValidationError",
    "TemplateSerializer",
]
