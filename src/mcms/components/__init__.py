"""Public API for mcms.components."""

__version__: str = "0.1.0"

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.components.registry import ComponentRegistry

__all__ = [
    "Component",
    "ComponentMetadata",
    "ComponentRegistry",
]
