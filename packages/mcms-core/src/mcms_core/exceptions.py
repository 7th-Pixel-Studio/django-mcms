"""
Framework-wide exception hierarchy for django-mcms.

All framework packages should inherit from these exceptions rather
than raising generic Python exceptions.
"""

# Base Exception
class MCMSError(Exception):
    """Base exception for all django-mcms errors."""

# Configuration Errors
class ConfigurationError(MCMSError):
    """Raised when the framework configuration is invalid."""

# Registry Errors
class RegistryError(MCMSError):
    """Raised when an error occurs while interacting with a registry."""

class RegistryItemAlreadyRegisteredError(RegistryError):
    """Raised when attempting to register an item that is already registered."""

class RegistryItemNotFoundError(RegistryError):
    """Raised when attempting to access an item that is not registered."""

# Plugin Errors
class PluginError(MCMSError):
    """Raised when an error occurss at plugin-level"""

# Validation Errors
class ValidationError(MCMSError):
    """Raised when framework-level validation fails."""

# Validation Errors
class SerializationError(MCMSError):
    """Raised when serialization or deserialization fails."""

# Rendering Erros
class RenderingError(MCMSError):
    """Raised when content rendering fails."""

# Discovery Errors
class DiscoveryError(MCMSError):
    """Raised when automatic discovery of framework resources fails."""

# Dependency Errors
class DependencyError(MCMSError):
    """Raised when a required dependency is unavailable or incompatible."""

# Package Errors
class PackageError(MCMSError):
    """Raised when a package cannot be loaded or initialized."""

# Content Errors
class ContentError(MCMSError):
    """Raised when a content cannot be loaded or initialized."""

# Design System Errors
class DesignSystemError(MCMSError):
    """Raised when a content cannot be loaded or initialized."""

# Components Errors
class ComponentError(MCMSError):
    """Raised when a component cannot be loaded or initialized."""

# Render Errors
class RenderError(MCMSError):
    """Raised when a renderer cannot be loaded or initialized."""

# Render Errors
class TemplateError(MCMSError):
    """Raised when a renderer cannot be loaded or initialized."""

# Page Errors
class PageError(MCMSError):
    """Raised when a renderer cannot be loaded or initialized."""