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

| ADR | Title | Status |
| --- | --- | --- |
| [ADR-001](ADR-001-Monorepo-Architecture.md) | Monorepo Architecture | Superseded by ADR-016 (16 December 2026) |
| [ADR-002](ADR-002-Package-Structure.md) | Package Structure | Superseded by ADR-016 (16 December 2026) |
| [ADR-003](ADR-003-uv-Workspace.md) | uv Workspace | Amended by ADR-016 (16 December 2026) |
| [ADR-004](ADR-004-Exceptions.md) | Exception Hierarchy | Accepted; implementation notes (17 December 2026) |
| [ADR-005](ADR-005-Field-Definitions-and-Model-Configuration-Architecture.md) | Canonical Field Definitions and Model Configuration Architecture | Accepted; implementation notes (17 December 2026) |
| [ADR-006](ADR-006-Design-System-Architecture.md) | Design System Architecture | Accepted |
| [ADR-007](ADR-007-Design-Language-and-Style-Values.md) | Design Language and Style Values | Accepted |
| [ADR-008](ADR-008-Theme-Definition.md) | Semantic Token-Based Theme Definition and Restricted CSS Values | Accepted, amended (17 December 2026) |
| [ADR-009](ADR-009-Rendering-Tree-Component-Architecture.md) | Recursive Component Tree and Layout Composition Architecture | Accepted; implementation notes (17 December 2026) |
| [ADR-010](ADR-010-Data-Binding-Architecture.md) | Declarative Component Data Binding Architecture | Superseded by ADR-014 (17 December 2026) |
| [ADR-011](ADR-011-RenderNode-Based-Rendering-Architecture.md) | RenderNode-Based Rendering Architecture | Accepted |
| [ADR-012](ADR-012-Template-Architecture.md) | Template Architecture | Accepted |
| [ADR-013](ADR-013-Files-Architecture.md) | MCMS Files Architecture | Accepted |
| [ADR-014](ADR-014-Data-Binding-and-Context-Architecture.md) | MCMS Data Binding and Context Architecture | Accepted; implementation notes (17 December 2026) |
| [ADR-015](ADR-015-Plugins-Architecture.md) | MCMS Plugin System | Accepted, amended (17 December 2026) |
| [ADR-016](ADR-016-Single-Distribution.md) | Single Distribution with Sub-packages | Accepted (16 December 2026) |
| [ADR-017](ADR-017-Sites-and-Editor-Permissions.md) | Sites and Editor Permissions | Accepted (16 December 2026) |
| [ADR-018](ADR-018-Viewer-Context-and-Access-Rules.md) | Viewer Context and Access Rules | Accepted (21 December 2026) |
| [ADR-019](ADR-019-Shared-Sections.md) | Shared Sections | Accepted (21 December 2026) |
| [ADR-020](ADR-020-Menus.md) | Menus | Accepted (21 December 2026) |
| [ADR-021](ADR-021-Theme-Store.md) | Theme store | Accepted (22 December 2026) |

## ADR Status

Each ADR has one of the following statuses:

| Status     | Description                                                                     |
| ---------- | ------------------------------------------------------------------------------- |
| Proposed   | The decision has been suggested but not yet accepted.                           |
| Accepted   | The decision has been agreed upon and should guide development.                 |
| Superseded | The decision has been replaced by a newer ADR.                                  |
| Amended    | Accepted, with later changes recorded in the ADR or in a newer one.             |
| Deprecated | The decision is no longer recommended but is retained for historical reference. |

## Contributing

When introducing a significant architectural change:

1. Create a new ADR using the next available number.
2. Clearly describe the context, decision, and consequences.
3. Reference any related ADRs where appropriate.
4. Update this index to include the new ADR.

When the implementation differs from an accepted ADR, either change the
code, or record the difference in an "Implementation notes" section (small
differences) or a new ADR that amends or supersedes it (changed decisions).

Architectural decisions should be documented before or alongside implementation to ensure the codebase remains aligned with the project's design principles.
