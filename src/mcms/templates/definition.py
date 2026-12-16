"""
Template definitions for MCMS.

This module defines the domain object used to describe a reusable MCMS
template.

A template does not introduce its own tree representation. Instead, it
owns a RenderTree provided by ``mcms.render``. This keeps rendering and
tree manipulation responsibilities within the render package.
"""

from dataclasses import dataclass

from mcms.render.tree import RenderTree
from mcms.templates.enums import TemplateKind


@dataclass(frozen=True, slots=True)
class TemplateDefinition:
    """
    Defines a reusable MCMS template.

    A template consists of metadata describing its intended use together
    with a RenderTree containing the actual component composition.

    The RenderTree is deliberately reused from ``mcms.render`` rather
    than duplicated here. This means that templates, pages, and other
    renderable compositions can all operate on the same runtime tree
    representation.

    Attributes:
        identifier:
            The unique identifier of the template.

        name:
            The human-readable name of the template.

        kind:
            The intended scope of the template. This is represented by
            ``TemplateKind`` and does not alter the underlying tree
            structure.

        tree:
            The RenderTree that defines the template's component
            composition.

        description:
            Optional human-readable description of the template.
    """

    identifier: str
    name: str
    kind: TemplateKind
    tree: RenderTree
    description: str = ""

    def instantiate(self) -> RenderTree:
        """
        Create a new RenderTree instance from this template.

        Instantiation delegates cloning to RenderTree. This ensures that
        all RenderNode cloning rules remain owned by mcms.render,
        including generation of new node identifiers.

        Returns:
            A new RenderTree containing a cloned version of the
            template's component composition.

        Raises:
            AttributeError:
                If the RenderTree implementation does not expose the
                expected cloning operation.
        """
        return self.tree.clone()
