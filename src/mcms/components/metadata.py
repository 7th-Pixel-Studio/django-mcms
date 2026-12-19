"""
Component metadata for django-mcms.

This module contains descriptive metadata associated with MCMS
components.

Metadata describes a component for purposes such as discovery,
administration interfaces, documentation and component selection.
It does not define how a component renders.
"""

from dataclasses import dataclass
from typing import Any


@dataclass(
    frozen=True,
    slots=True,
)
class ComponentMetadata:
    """
    Immutable metadata describing an MCMS component.

    Parameters
    ----------
    identifier:
        Stable identifier for the component.

    label:
        Human-readable name displayed to users.

    description:
        Human-readable description of the component.

    category:
        Category used to organize components in administrative
        interfaces.

    icon:
        Optional identifier for an icon representing the component.

    tags:
        Optional searchable tags associated with the component.

    variants:
        Named looks of the component (``("secondary", "ghost")``). The editor
        offers them; the element gets the class ``<identifier>--<variant>``.
    """

    identifier: str

    label: str

    description: str = ""

    category: str = "general"

    icon: str | None = None

    tags: tuple[str, ...] = ()

    variants: tuple[str, ...] = ()

    def serialize(self) -> dict[str, Any]:
        """Describe the component for the editor."""
        return {
            "identifier": self.identifier,
            "label": self.label,
            "description": self.description,
            "category": self.category,
            "icon": self.icon,
            "tags": list(self.tags),
            "variants": list(self.variants),
        }
