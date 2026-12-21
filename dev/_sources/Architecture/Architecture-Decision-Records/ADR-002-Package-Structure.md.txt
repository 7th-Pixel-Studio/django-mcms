# ADR-002: Package Structure

**Status:** Superseded by [ADR-016](ADR-016-Single-Distribution.md) (16 December 2026)

> This record is kept for history. Since milestone M0, MCMS is one distribution (`django-mcms`) whose sub-packages live in `src/mcms/`. See ADR-016.

## Context

Every framework package should have a consistent structure to simplify development, testing, documentation, and publishing.

The structure should follow modern Python packaging recommendations while remaining familiar to Django developers.

## Decision

All reusable packages shall adopt the following layout.

```text
package-name/
│
├── pyproject.toml
├── README.md
├── src/
│   └── package_name/
├── tests/
└── docs/
```

### Source Code

Python source code shall be located inside the src/ directory.

### Tests

Each package owns its unit tests.

### Documentation

Each package may include package-specific documentation.

## Rationale

The src layout prevents accidental imports from the repository root during development and ensures that packages are tested exactly as they will be installed.

Keeping tests alongside each package improves maintainability and package independence.

## Consequences

### Positive

- Prevents import shadowing.
- Encourages proper packaging.
- Supports independent package publication.
- Clear separation between implementation and tests.

### Negative

- Slightly more verbose directory structure.
- Requires developers to understand the src layout.

## Alternatives Considered

### Flat package layout

A flat layout was considered.

Although simpler for small projects, it increases the likelihood of accidental imports and packaging errors.

The src layout is recommended for reusable libraries and frameworks.

## References

- Python Packaging User Guide
- ADR-001 Monorepo Architecture
