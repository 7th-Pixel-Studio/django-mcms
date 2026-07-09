# Architecture Decision Records (ADRs)

This directory contains the **Architecture Decision Records (ADRs)** for the **django-mcms** project.

ADRs document significant architectural decisions made during the design and development of the framework. They provide context for why a decision was made, the alternatives that were considered, and the impact of that decision on the project.

The purpose of maintaining ADRs is to:

- Record important architectural decisions.
- Provide historical context for contributors.
- Promote consistency across the framework.
- Reduce repeated discussions about previously agreed decisions.
- Serve as a reference when extending or refactoring the project.

## ADR Index

| ADR     | Title                 | Status   |
| ------- | --------------------- | -------- |
| ADR-001 | Monorepo Architecture | Accepted |
| ADR-002 | Package Structure     | Accepted |
| ADR-003 | uv Workspace          | Accepted |

## ADR Status

Each ADR has one of the following statuses:

| Status     | Description                                                                     |
| ---------- | ------------------------------------------------------------------------------- |
| Proposed   | The decision has been suggested but not yet accepted.                           |
| Accepted   | The decision has been agreed upon and should guide development.                 |
| Superseded | The decision has been replaced by a newer ADR.                                  |
| Deprecated | The decision is no longer recommended but is retained for historical reference. |

## Contributing

When introducing a significant architectural change:

1. Create a new ADR using the next available number.
2. Clearly describe the context, decision, and consequences.
3. Reference any related ADRs where appropriate.
4. Update this index to include the new ADR.

Architectural decisions should be documented before or alongside implementation to ensure the codebase remains aligned with the project's design principles.
