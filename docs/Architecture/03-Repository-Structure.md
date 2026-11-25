# Repository Structure

**Project:** django-mcms

**Documentation Version:** 0.1.0

**Status:** Accepted

**Applies To:** Entire Project

**Author:** 7th Pixel Studio

---

# Purpose

This document defines the organization of the django-mcms source repository.

The repository structure shall provide a predictable, maintainable, and scalable workspace for developing the framework while allowing each package to remain independently installable and versioned.

The repository structure is considered part of the project's architecture and shall be followed by all official packages.

---

# Scope

This document defines:

- Repository layout
- Package organization
- Workspace structure
- Naming conventions
- Package responsibilities
- Dependency direction
- Versioning strategy
- Development workflow

Implementation details are intentionally excluded.

---

# Repository Philosophy

django-mcms shall be developed within a single Git repository (monorepo).

The repository exists to simplify:

- Development
- Testing
- Documentation
- Continuous Integration
- Package coordination
- Cross-package refactoring

The monorepo shall not reduce package independence.

Each package shall remain installable and versioned independently.

---

# Repository Layout

The repository shall be organized as follows.

```text
django-mcms/

├── packages/
├── demo/
├── docs/
├── scripts/
├── tools/
├── tests/
├── .github/
├── pyproject.toml
├── uv.lock
├── README.md
├── LICENSE
└── CONTRIBUTING.md
```

---

# Top-Level Directories

## packages/

Contains all official django-mcms packages.

Each package shall define a single primary responsibility.

Packages shall not contain unrelated functionality.

---

## demo/

Contains demonstration applications showcasing framework capabilities.

Demonstrations serve as reference implementations.

Examples may include:

- Minimal
- Blog
- Portfolio
- Church
- Company
- Documentation Site

Each demonstration should exercise different framework features.

---

## docs/

Contains all project documentation.

Documentation shall follow the hierarchy defined in `docs/README.md`.

---

## scripts/

Contains project automation scripts.

Examples include:

- Release automation
- Documentation generation
- Code quality checks
- Package publishing
- Development utilities

Scripts should not contain framework logic.

---

## tools/

Contains internal development tooling.

Examples include:

- Code generators
- Validation utilities
- Build helpers

Tools exist to improve development efficiency and are not part of the public framework.

---

## tests/

Contains integration and workspace-level tests.

Package-specific tests shall remain within their respective packages.

---

## .github/

Contains GitHub configuration.

Examples include:

- Workflows
- Issue templates
- Pull request templates
- Funding information

---

# Package Organization

Every official package shall reside beneath:

```text
packages/
```

Example:

```text
packages/

mcms-core/

mcms-design-system/

mcms-renderer/

mcms-components/

mcms-pages/
```

Each package shall contain its own:

- Source code
- Tests
- Documentation
- pyproject.toml
- Version information

Packages shall remain independently installable.

---

# Standard Package Layout

Every package should follow a consistent structure.

```text
mcms-example/

├── src/
│   └── mcms_example/
│
├── tests/
│
├── docs/
│
├── pyproject.toml
│
├── README.md
│
├── LICENSE
│
└── CHANGELOG.md
```

Packages may introduce additional directories where justified.

---

# Workspace

The repository shall use a uv Workspace.

The Workspace exists solely for development convenience.

Workspace membership shall not imply runtime dependencies.

Packages shall remain installable outside the Workspace.

---

# Dependency Rules

Dependencies shall flow from lower-level packages toward higher-level packages.

Higher-level packages shall not introduce dependencies into foundational packages.

Circular dependencies are prohibited.

Example dependency direction:

```text
mcms-core

↓

mcms-design-system

↓

mcms-renderer

↓

mcms-components

↓

mcms-pages

↓

Applications
```

Packages shall depend only upon the functionality they require.

---

# Package Responsibilities

Each package shall have a clearly documented responsibility.

Packages should not overlap significantly in purpose.

If a package begins serving multiple unrelated concerns, it should be evaluated for decomposition.

---

# Naming Conventions

Official package names shall follow the convention:

```text
mcms-<name>
```

Examples:

- mcms-core
- mcms-renderer
- mcms-pages
- mcms-design-system

Python module names should use:

```text
mcms_<name>
```

Examples:

- mcms_core
- mcms_renderer
- mcms_pages

---

# Documentation

Every package shall include:

- README
- API documentation
- Usage examples
- Public API reference
- Changelog

Documentation is considered part of the package.

---

# Testing

Every package shall include automated tests covering all public features.

Workspace-level integration tests belong in the repository-level `tests/` directory.

---

# Versioning

Packages shall follow Semantic Versioning.

Packages may have independent versions.

Example:

```text
mcms-core

1.0.0

mcms-renderer

0.7.0

mcms-pages

0.3.1
```

Package versions are not required to match.

---

# Release Strategy

Packages should be releasable independently.

A package release should not require releasing unrelated packages.

The repository shall support coordinated releases when appropriate.

---

# Continuous Integration

Continuous Integration shall validate:

- Code formatting
- Static analysis
- Type checking
- Documentation
- Package builds
- Automated tests

CI should execute package-specific tasks where possible.

---

# Public vs Private Projects

The django-mcms repository contains the public framework.

Private tooling developed by 7th Pixel Studio shall exist in separate repositories.

Private tooling shall consume documented public APIs.

The framework shall not depend upon private tooling.

---

# Future Growth

The repository structure shall support:

- Additional packages
- New renderers
- Community extensions
- Additional demonstrations
- Documentation website
- Future development tools

Structural changes should preserve predictability.

---

# Summary

The django-mcms repository is organized as a monorepo containing independently installable packages developed within a shared workspace.

The repository emphasizes modularity, predictable organization, package independence, comprehensive documentation, automated testing, and long-term maintainability.

All future additions to the repository should conform to the structure and principles defined in this document.
