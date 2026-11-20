"""
MCMS Templates.

Provides reusable template definitions built on top of the existing
MCMS RenderTree architecture.
"""

from mcms_templates.enums import TemplateKind
from mcms_templates.definition import TemplateDefinition
from mcms_templates.registry import TemplateRegistry
from mcms_templates.exceptions import TemplateValidationError
from mcms_templates.serialization import TemplateSerializer
from mcms_templates.validator import validate_template

__all__ = [
    "TemplateKind",
    "TemplateDefinition",
    "TemplateRegistry",
    "validate_template",
    "TemplateValidationError",
    "TemplateSerializer",
]
