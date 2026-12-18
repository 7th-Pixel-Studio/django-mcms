# ADR-004: Exception Hierarchy

**Status:** Accepted; see "Implementation notes" at the end

## Context

The `django-mcms` framework is composed of multiple independent packages that share a common foundation. A consistent exception hierarchy is required to provide predictable error handling across the framework while allowing individual packages to define domain-specific exceptions.

The framework should avoid raising generic Python exceptions for framework-specific failures and should not replace Django's existing exception hierarchy.

## Decision

The `mcms.core` package shall define the base exception hierarchy for the framework.

All framework-specific exceptions shall inherit from `MCMSError`.

Individual packages may define additional exceptions that inherit from `MCMSError` or one of its subclasses where appropriate.

The initial hierarchy is defined as follows:

```text
Exception
│
└── MCMSError
    │
    ├── ConfigurationError
    ├── RegistryError
    ├── ValidationError
    ├── SerializationError
    └── DependencyError
```

### MCMSError

The root exception for all framework-specific errors.

### ConfigurationError

Raised when the framework or one of its packages is incorrectly configured.

### RegistryError

Raised when an error occurs while interacting with framework registries, such as duplicate registrations or missing registrations.

### ValidationError

Raised for framework-level validation failures that are not handled by Django's model or form validation.

### SerializationError

Raised when serialization or deserialization of framework data fails.

### DependencyError

Raised when a required dependency is missing, unavailable, or incompatible.

## Rationale

A shared exception hierarchy provides a consistent mechanism for reporting errors throughout the framework.

Using a single base exception allows consumers to catch all framework-related errors with a single `except` clause while still supporting more specific exception handling when required.

Keeping the hierarchy within `mcms.core` ensures that all packages share the same error model without introducing unnecessary coupling.

## Consequences

### Positive

- Consistent error handling across all packages.
- Clear separation between framework and Django exceptions.
- Easy extension by feature packages.
- Simplified debugging and logging.
- Stable public API for framework consumers.

### Negative

- Package-specific exceptions must be maintained alongside the shared hierarchy.
- The hierarchy may evolve as new framework concepts are introduced.

## Package Responsibilities

The `mcms.core` package defines only framework-wide exceptions.

Feature packages are responsible for defining exceptions specific to their domain.

Examples include:

- `mcms.pages`: `PageError`, `PageTreeError`
- `mcms.content`: `ContentError`, `RevisionError`
- `mcms.design`: `ThemeError`, `DesignError`
- `mcms_media`: `MediaError`, `StorageError`

These exceptions should inherit from `MCMSError` or one of its subclasses where appropriate.

## Alternatives Considered

### Using Python built-in exceptions

Using only Python's built-in exceptions was considered.

This approach was rejected because it makes it difficult for framework users to distinguish framework-specific failures from general application errors.

### Extending Django's exception hierarchy

Using Django's exception classes as the framework's primary hierarchy was also considered.

This approach was rejected because many framework concerns, such as registries, package discovery, serialization, and configuration, exist independently of Django's model and form systems.

## References

- ADR-001: Monorepo Architecture
- ADR-002: Package Structure
- ADR-003: uv Workspace

## Implementation notes (0.1.0, 17 December 2026)

The hierarchy is implemented as decided. The package examples above were
written before the packages existed; the actual package bases are
`ContentError`, `ComponentError`, `DataError`, `DesignSystemError`,
`RenderError`, `TemplateError`, `PageError`, `MCMSLayoutError`, `FileError`,
`PluginError` and `SeedError`, all subclasses of `MCMSError` (list:
[API: exceptions](../../API/python.md#exceptions)). There is no
`mcms_media` package; files are `mcms.files`.
