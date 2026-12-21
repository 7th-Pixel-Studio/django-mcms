# ADR-003: uv Workspace

**Status:** Amended by [ADR-016](ADR-016-Single-Distribution.md) (16 December 2026)

> The uv workspace is kept, but it now has two members: the `django-mcms` distribution at the repository root and the `mcms-demo` application. See ADR-016.

## Context

The framework consists of multiple local packages that are developed simultaneously.

A development workflow is required that allows these packages to reference one another without repeatedly rebuilding or reinstalling them.

## Decision

Package management shall use uv workspaces.

Workspace packages shall:

- remain independently publishable
- declare explicit dependencies on one another
- be referenced through `tool.uv.sources`
- share a single virtual environment

All development shall occur from the workspace root.

## Rationale

uv workspaces provide fast dependency resolution while preserving package boundaries.

Using explicit workspace sources makes dependencies visible and avoids implicit coupling between packages.

A shared virtual environment simplifies local development while ensuring package metadata remains accurate.

## Consequences

### Positive

- Fast dependency resolution.
- Single virtual environment.
- Consistent local development.
- Independent package publication.
- Explicit dependency relationships.

### Negative

- Requires understanding workspace configuration.
- New packages require updates to workspace metadata.

## Alternatives Considered

### Editable installs

Editable installs (`pip install -e`) were considered.

While suitable for individual packages, they become cumbersome when managing many interdependent packages.

### Independent virtual environments

Maintaining one environment per package was also considered.

This approach increases isolation but significantly complicates framework development and integration testing.

## References

- uv Documentation
- ADR-001 Monorepo Architecture
- ADR-002 Package Structure
