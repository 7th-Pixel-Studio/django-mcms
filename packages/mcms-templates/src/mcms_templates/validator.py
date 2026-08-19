"""
Validation utilities for MCMS templates.

This module contains validation logic specific to TemplateDefinition.

The validator intentionally does not duplicate RenderTree validation.
The RenderTree is owned by mcms_render, so any validation concerning
the internal correctness of the tree should remain within that package.
"""

from mcms_templates.definition import TemplateDefinition
from mcms_templates.exceptions import TemplateValidationError
from mcms_templates.enums import TemplateKind

from mcms_render import RenderTree

def validate_template(
    template: TemplateDefinition,
) -> None:
    """
    Validate a template definition.

    The validation performed here is limited to concerns owned by
    mcms_templates:

    - the template identifier must be non-empty;
    - the template name must be non-empty;
    - the template kind must be a TemplateKind;
    - the template must contain a RenderTree.

    The internal validity of the RenderTree is deliberately delegated
    to mcms_render.

    Args:
        template:
            The template definition to validate.

    Raises:
        TemplateValidationError:
            If the template contains invalid template-level metadata.
    """
    errors: list[str] = []

    if not template.identifier.strip():
        errors.append("Template identifier must not be empty.")

    if not template.name.strip():
        errors.append("Template name must not be empty.")

    if not isinstance(template.kind, TemplateKind):
        errors.append(
            "Template kind must be an instance of TemplateKind."
        )

    if not isinstance(template.tree, RenderTree):
        errors.append(
            "Template tree must be an instance of RenderTree."
        )

    if errors:
        raise TemplateValidationError(
            "Template validation failed: " + " ".join(errors)
        )