"""
MCMS Core.

Shared functionality used throughout the Django MCMS framework.
"""

__version__: str = "0.1.0"

from .exceptions import (
    ConfigurationError,
    DependencyError,
    DiscoveryError,
    MCMSError,
    PackageError,
    RegistryError,
    RegistryItemAlreadyRegisteredError,
    RegistryItemNotFoundError,
    SerializationError,
    ValidationError,
)
from .registry import Registry
from .settings import mcms_settings

__all__ = [
    "MCMSError",
    "ConfigurationError",
    "RegistryError",
    "RegistryItemAlreadyRegisteredError",
    "RegistryItemNotFoundError",
    "ValidationError",
    "SerializationError",
    "RenderingError",
    "DiscoveryError",
    "DependencyError",
    "PackageError",
    "Registry",
    "mcms_settings",
]
