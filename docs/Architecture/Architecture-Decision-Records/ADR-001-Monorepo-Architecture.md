# ADR-001: Monorepo Architecture

**Status:** Superseded by [ADR-016](ADR-016-Single-Distribution.md) (16 December 2026)

> This record is kept for history. Since milestone M0, MCMS is one distribution (`django-mcms`) whose sub-packages live in `src/mcms/`. See ADR-016.

## Context

The django-mcms project is intended to become a modular content management framework composed of multiple reusable Python and Django packages. These packages are developed together, but should remain independently installable and publishable.

The project also requires a development environment where all packages can be tested together while sharing tooling, documentation, and continuous integration.

## Decision

The project will adopt a monorepo architecture.

The repository will contain:

- Development applications
- Reusable packages
- Shared documentation
- Shared tooling
- Repository-wide integration tests

The top-level structure shall be:

```text
django-mcms/
│
├── apps/
├── packages/
├── tests/
├── docs/
├── scripts/
└── pyproject.toml
```

### apps/

Contains Django applications used during development.

Applications in this directory are not distributed as part of the framework.

Their purpose is to:

develop packages
run local servers
demonstrate framework capabilities
perform integration testing

### packages/

Contains independently installable Python packages.

Each package:

owns its source code
owns its tests
owns its documentation
owns its package metadata

### tests/

Contains repository-wide integration tests that verify interactions between packages.

### docs/

Contains all project documentation.

### scripts/

Contains automation scripts for development and release management.

## Rationale

A monorepo provides a single source of truth for the framework while allowing packages to evolve independently.

It simplifies:

- refactoring across package boundaries
- shared documentation
- dependency management
- continuous integration
- coordinated releases
- Consequences

### Positive

- Single repository to manage.
- Easier cross-package refactoring.
- Shared tooling and CI configuration.
- Consistent documentation.
- Simplified contributor onboarding.

### Negative

- Larger repository size.
- More complex dependency graph.
- Release management requires coordination between packages.

## Alternatives Considered

### Multiple repositories

Maintaining one repository per package was considered.

Although this improves package isolation, it introduces significant maintenance overhead, complicates cross-package development, and makes coordinated changes more difficult.

The monorepo approach better aligns with the goals of django-mcms.

## References

- Repository README
- ADR-002 Package Structure
- ADR-003 uv Workspace
