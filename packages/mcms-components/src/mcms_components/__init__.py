"""Public API for mcms_components."""

__version__: str = "0.1.0"

from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata
from mcms_components.registry import ComponentRegistry

__all__ = [
    "Component",
    "ComponentMetadata",
    "ComponentRegistry",
]
