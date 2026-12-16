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
    """

    identifier: str

    label: str

    description: str = ""

    category: str = "general"

    icon: str | None = None

    tags: tuple[str, ...] = ()

    def serialize(self) -> dict[str, Any]:
        return {
            "identifier": self.identifier,
            "label": self.label,
            "description": self.description,
            "category": self.category,
            "icon": self.icon,
            "tags": list(self.tags),
        }
