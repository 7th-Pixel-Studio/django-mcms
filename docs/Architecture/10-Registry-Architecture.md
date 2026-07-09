# Registry Architecture

**Project:** django-mcms

**Documentation Version:** 0.1.0

**Status:** Draft

**Applies To:** django-mcms

**Author:** 7th Pixel Studio

---

# Purpose

This document defines the Registry Architecture of django-mcms.

Registries provide a standardized mechanism for discovering, registering, validating, and exposing framework resources.

They enable independently developed packages to participate in the platform without requiring direct knowledge of one another.

---

# Scope

This document introduces:

- Registry Philosophy
- Registries
- Registry Responsibilities
- Registry Contracts
- Discovery
- Registration
- Validation
- Lifecycle

Implementation details are intentionally excluded.

---

# Design Philosophy

Registries provide discovery rather than implementation.

They expose metadata and capabilities while remaining independent of business logic.

Registries are passive architectural services.

They coordinate framework resources without controlling their execution.

---

# What is a Registry?

A Registry is a framework service responsible for maintaining information about a particular category of resources.

A Registry enables resources to be discovered and consumed through documented contracts rather than direct implementation dependencies.

Registries do not own the resources they manage.

---

# Registry Responsibilities

A Registry is responsible for:

- Discovering resources
- Registering resources
- Exposing metadata
- Validating registrations
- Providing lookup services
- Enumerating registered resources

Registries shall not execute application business logic.

---

# Registry Categories

The framework may define multiple registries.

Examples include:

- Component Registry
- Renderer Registry
- Design Registry
- Validator Registry
- Asset Provider Registry
- Content Provider Registry
- Importer Registry
- Exporter Registry
- Editor Registry

Additional registries may be introduced in future revisions.

---

# Registration

Resources participate in the framework through registration.

Registration provides metadata describing:

- Identity
- Version
- Capabilities
- Supported contracts
- Dependencies

Registration shall be deterministic.

---

# Discovery

Registries support discovery of compatible resources.

Discovery mechanisms are implementation-specific and may include:

- Configuration
- Python package metadata
- Application startup
- Explicit registration

The architecture does not prescribe a single discovery strategy.

---

# Lookup

Registries provide lookup services based on documented identifiers.

Lookup behaviour shall be deterministic.

Registries should return resources based on semantic identifiers rather than implementation-specific details.

---

# Enumeration

Registries shall support enumeration of registered resources.

Enumeration enables:

- Tooling
- Documentation generation
- Editor integration
- Validation
- Diagnostics

Enumeration order shall be deterministic where applicable.

---

# Validation

Registries shall validate:

- Identifier uniqueness
- Contract compatibility
- Version compatibility
- Dependency integrity
- Registration completeness

Invalid registrations shall not become active.

---

# Lifecycle

Resources participate in a defined registration lifecycle.

The conceptual lifecycle is:

```text
Discovery
        │
        ▼
Registration
        │
        ▼
Validation
        │
        ▼
Activation
        │
        ▼
Availability
        │
        ▼
Removal
```

Each registry may define additional lifecycle stages appropriate to the managed resource type.

---

# Metadata

Registries expose metadata describing registered resources.

Metadata may include:

- Name
- Identifier
- Description
- Version
- Category
- Capabilities
- Documentation references

Metadata enables tooling and runtime discovery without requiring implementation inspection.

---

# Isolation

Registries shall remain isolated from the internal implementation of registered resources.

They communicate exclusively through documented contracts.

This preserves modularity and allows resources to evolve independently.

---

# Relationship to the Extension Architecture

Registries provide the discovery and registration mechanisms through which Extensions participate in the framework.

Extensions are consumers of Registry services.

---

# Relationship to the Component Architecture

Components are discovered and exposed through the Component Registry.

Editors, Renderers, and validation systems obtain Component metadata through the Registry rather than inspecting Component implementations.

---

# Relationship to the Rendering Architecture

The Rendering Engine discovers Renderer implementations through the Renderer Registry.

Renderer selection is based on documented capabilities and compatibility rather than implementation details.

---

# Relationship to the Design System

Design-related resources, such as Design Providers or future design extensions, may be exposed through dedicated registries.

The Design System consumes these resources through documented registry contracts.

---

# Relationship to Editors

Editors consume registry metadata to discover available Components, Design resources, Renderers, and other framework capabilities.

Registries provide discovery services but remain independent of editor implementation.

---

# Relationship to Catalogs

Registries and Catalogs serve different purposes.

Registries are responsible for discovery, registration, validation, and lookup.

Catalogs are responsible for organizing and presenting registered resources for users.

Catalogs consume Registry metadata but are not part of the Registry Architecture.

---

# Extensibility

Applications and future framework revisions may introduce additional registries.

New registries should follow the same architectural principles and expose resources through documented contracts.

---

# Summary

The Registry Architecture provides the discovery and coordination mechanisms that enable django-mcms to function as a modular platform.

By separating discovery from implementation, registries allow independently developed Components, Renderers, Extensions, and other framework resources to participate in the system through stable, documented contracts.

This architecture promotes loose coupling, deterministic behavior, extensibility, and a consistent developer experience across the entire django-mcms ecosystem.
