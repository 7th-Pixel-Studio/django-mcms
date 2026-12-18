"""
Validation utilities for MCMS templates.

This module contains validation logic specific to TemplateDefinition.

The validator intentionally does not duplicate RenderTree validation.
The RenderTree is owned by mcms.render, so any validation concerning
the internal correctness of the tree should remain within that package.
"""

from mcms.render.tree import RenderTree
from mcms.templates.definition import TemplateDefinition
from mcms.templates.enums import TemplateKind
from mcms.templates.exceptions import TemplateValidationError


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
    to mcms.render.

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

    # Checked at run time too: templates may be built from untyped data.
    kind: object = template.kind
    tree: object = template.tree

    if not isinstance(kind, TemplateKind):
        errors.append("Template kind must be an instance of TemplateKind.")

    if not isinstance(tree, RenderTree):
        errors.append("Template tree must be an instance of RenderTree.")

    if errors:
        raise TemplateValidationError("Template validation failed: " + " ".join(errors))
