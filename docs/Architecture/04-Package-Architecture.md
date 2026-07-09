# Package Architecture

**Project:** django-mcms

**Documentation Version:** 0.1.0

**Status:** Draft

**Applies To:** All Packages

**Author:** 7th Pixel Studio

---

# Purpose

This document defines the architectural organization of packages within django-mcms.

Packages are organized into architectural layers based on their responsibilities rather than their implementation details.

Each layer establishes clear dependency rules that promote modularity, maintainability, and long-term stability.

---

# Scope

This document defines:

- Architectural Layers
- Package Responsibilities
- Dependency Direction
- Communication Rules
- Stability Expectations
- Layer Expansion Guidelines

Implementation details are intentionally excluded.

---

# Architectural Philosophy

Packages shall be organized according to responsibility.

Each package belongs to exactly one Architectural Layer.

Packages within a lower layer shall remain independent of higher layers.

Higher layers may depend upon lower layers but shall not modify their responsibilities.

---

# Architectural Layers

The framework consists of four Architectural Layers.

```text
Applications
        ▲
Capabilities
        ▲
Infrastructure
        ▲
Foundation
```

Dependencies shall always flow downward.

Knowledge shall never flow upward.

---

# Layer Responsibilities

## Foundation

The Foundation layer provides the fundamental building blocks of the framework.

Foundation packages define shared abstractions that are independent of CMS functionality.

Examples include:

- mcms-core
- mcms-registry
- mcms-utils

Foundation packages shall:

- expose stable public APIs;
- avoid unnecessary dependencies;
- remain framework-agnostic where practical;
- have no knowledge of higher architectural layers.

Foundation packages should change infrequently.

---

## Infrastructure

Infrastructure packages provide the services that enable the framework.

Examples include:

- mcms-renderer
- mcms-design-system
- mcms-components
- mcms-validation
- mcms-api

Infrastructure packages shall:

- build upon Foundation packages;
- provide reusable framework services;
- avoid implementing CMS-specific business logic;
- expose extension points through documented public APIs.

Infrastructure packages should remain reusable across multiple Capability packages.

---

## Capabilities

Capability packages implement CMS functionality by composing Infrastructure packages.

Examples include:

- mcms-pages
- mcms-media
- mcms-navigation
- mcms-search
- mcms-forms
- mcms-blog

Capability packages shall:

- implement specific CMS features;
- avoid duplicating infrastructure;
- depend only upon the infrastructure they require;
- expose their own public APIs where appropriate.

Capability packages should remain optional.

Applications should install only the capabilities they require.

---

## Applications

Applications consume framework packages to build complete solutions.

Applications include:

- demonstration projects;
- production websites;
- custom products;
- private tooling.

Applications are not part of the framework.

Applications may compose any combination of Capability, Infrastructure, and Foundation packages.

Framework packages shall never depend upon Applications.

---

# Dependency Rules

The following dependency rules are mandatory.

## Allowed Dependencies

Foundation

→ No framework layer dependencies.

Infrastructure

→ Foundation.

Capabilities

→ Infrastructure and Foundation.

Applications

→ Any framework layer.

---

## Prohibited Dependencies

Foundation shall not depend upon Infrastructure, Capabilities, or Applications.

Infrastructure shall not depend upon Capabilities or Applications.

Capabilities shall not depend upon Applications.

Framework packages shall never depend upon demonstration applications.

Circular dependencies between packages are prohibited.

---

# Communication

Packages shall communicate only through documented public APIs.

Implementation details shall remain private to the owning package.

Direct access to another package's internal modules should be avoided.

---

# Package Responsibilities

Each package shall have a single primary responsibility.

A package should not combine unrelated concerns.

If a package grows beyond its intended responsibility, it should be evaluated for decomposition into multiple packages.

---

# Public APIs

Every package shall explicitly define its public API.

Undocumented interfaces shall be considered internal.

Only documented public APIs are subject to semantic versioning guarantees.

---

# Stability

Lower architectural layers are expected to remain more stable than higher layers.

Expected stability generally follows the order:

Foundation

↓

Infrastructure

↓

Capabilities

↓

Applications

Breaking changes become progressively more acceptable toward higher layers.

---

# Extensibility

New functionality should be introduced through:

- Registries;
- Plugins;
- Components;
- Public APIs;
- New packages.

Existing framework packages should not require modification to support common extension scenarios.

---

# Package Independence

Packages shall remain independently installable.

Workspace membership shall not introduce hidden runtime dependencies.

Each package shall define its own:

- dependencies;
- version;
- documentation;
- tests;
- release history.

---

# Versioning

Packages shall follow Semantic Versioning.

Packages may evolve independently.

A breaking change in one package shall not require version changes in unrelated packages.

---

# Package Lifecycle

Official packages should progress through the following lifecycle.

```text
Proposal

↓

Architecture

↓

Implementation

↓

Testing

↓

Documentation

↓

Release

↓

Maintenance
```

New packages should not bypass the architectural review process.

---

# Future Growth

Additional Architectural Layers should be introduced only when existing layers cannot adequately represent new responsibilities.

The number of layers should remain small to preserve architectural clarity.

---

# Summary

django-mcms organizes packages into four Architectural Layers:

- Foundation
- Infrastructure
- Capabilities
- Applications

Each package belongs to exactly one layer and has a clearly defined responsibility.

Dependencies flow from higher layers toward lower layers, while architectural knowledge flows only downward through documented public APIs.

This layered architecture promotes modularity, independent versioning, maintainability, and long-term scalability across the django-mcms ecosystem.
