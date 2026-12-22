# Principles

**Project:** django-mcms

**Documentation Version:** 0.1.0

**Status:** Accepted

**Applies To:** Entire Project

**Author:** 7th Pixel Studio

---

# Purpose

This document defines the architectural and engineering principles that guide the design, implementation, and evolution of django-mcms.

These principles establish the rules by which architectural decisions shall be evaluated.

Where multiple implementation approaches are possible, the approach that best satisfies these principles should be preferred.

---

# Scope

These principles apply to:

- Framework architecture
- Package design
- Public APIs
- Components
- Registries
- Renderers
- Design System
- Documentation
- Testing
- Development workflow

---

# Core Philosophy

django-mcms shall be developed according to the following philosophy:

> **Represent content as structured data. Build behaviour around the data. Render the behaviour into presentation. Enhance the presentation through interaction.**

Every architectural decision should reinforce this separation of concerns.

---

# Architectural Layers

The framework shall be organized into the following conceptual layers.

```text
Data
    ↓
Behavior
    ↓
Presentation
    ↓
Interaction
```

---

## Data

Represents the information managed by the framework.

Examples include:

- Pages
- Components
- Design System
- Content
- Configuration

The Data layer shall not depend upon higher layers.

---

## Behavior

Transforms and validates data.

Examples include:

- Renderers
- Registries
- Validation
- Effects
- Services

Behavior may depend upon Data.

Behavior shall not depend upon Presentation or Interaction.

---

## Presentation

Transforms Behaviour into output.

Examples include:

- HTML
- PDF
- Email
- Static Site Generation

Presentation may depend upon Behavior.

Presentation shall remain independent of Interaction.

---

## Interaction

Allows users and systems to interact with the framework.

Examples include:

- Visual Editors
- APIs
- HTMX
- JavaScript
- CLI Tools

Interaction depends upon every lower layer.

Lower layers shall not depend upon Interaction.

---

# Principles

## Documentation First

Architecture and public behaviour shall be documented before implementation begins.

Documentation is considered part of the implementation.

A feature is not complete until it has appropriate documentation.

---

## Structured Data First

Content shall be represented as structured data.

Presentation shall be derived from data.

Content shall never be embedded directly within presentation templates.

---

## Renderer Independence

The framework shall remain independent of any rendering technology.

Support for additional rendering targets should require the addition of new renderers rather than modification of existing framework behaviour.

---

## Design System Driven

Visual appearance shall be controlled through the Design System.

Components shall consume Design System tokens.

Components should not contain hard-coded visual values except where explicitly documented.

---

## Component Independence

Components shall be self-contained.

A Component should own:

- Template(s)
- Renderer integration
- Styling
- Client-side behaviour
- Configuration schema
- Tests
- Documentation

Components should have minimal knowledge of other Components.

---

## Registry-Based Discovery

Framework extensions shall be discovered through registries.

Hard-coded references between packages should be avoided.

New functionality should be added through registration rather than modification of framework internals.

---

## Public APIs Before Private Integrations

Every supported extension point shall be exposed through a documented public API.

Official tooling developed by 7th Pixel Studio shall consume the same public APIs available to third-party developers.

Private tooling shall not require privileged access to framework internals.

---

## Progressive Enhancement

Applications should remain functional without JavaScript wherever practical.

JavaScript should enhance user experience rather than implement essential functionality.

---

## Predictability

The framework shall favour convention over surprise.

Developers should be able to predict:

- Package layout
- Component structure
- Documentation location
- Testing location
- Extension mechanisms

Consistent structure reduces maintenance costs and improves developer productivity.

---

## Extensibility

Extension shall be preferred over modification.

Developers should extend the framework through:

- Registries
- Plugins
- Components
- Packages
- Public APIs

Framework internals should not require modification to introduce new capabilities.

---

## Modularity

Every package shall have a clearly defined responsibility.

Applications should enable only the sub-packages they require.

Package dependencies should remain explicit and minimal.

---

## Separation of Concerns

Content, rendering, styling, editing, and interaction shall remain independent architectural concerns.

Changes to one concern should have minimal impact on the others.

---

## Stability

Documented public APIs shall follow semantic versioning.

From version 1.0, breaking changes shall require:

- A major version increment.
- Appropriate documentation.
- An accepted ADR.

Before 1.0, a minor version may change the documented API; the change and
how to adapt to it shall be recorded in `CHANGELOG.md`.

---

## Testability

Every public feature shall be designed to support automated testing.

Testing shall verify documented behaviour rather than implementation details.

---

## Strong Typing

Public interfaces shall use explicit typing wherever practical.

Type information should improve correctness, readability, and tooling support.

---

## Simplicity

The simplest design that satisfies the documented requirements should be preferred.

Complexity should only be introduced where it provides demonstrable architectural value.

---

## Performance

Performance shall be considered throughout development.

Optimizations should not compromise readability, modularity, or correctness unless justified by measurable benefits.

---

## Backwards Compatibility

Backwards compatibility should be preserved for stable public APIs.

Breaking changes shall be deliberate, documented, and versioned.

---

# Decision Framework

When evaluating architectural proposals, contributors should consider the following questions.

1. Does the proposal align with the Vision?
2. Does it preserve the architectural layers?
3. Does it strengthen modularity?
4. Does it improve extensibility?
5. Does it preserve renderer independence?
6. Does it encourage predictable development?
7. Can it be documented clearly?
8. Can it be tested automatically?
9. Does it introduce unnecessary complexity?
10. Can it evolve without breaking existing users?

Proposals satisfying these questions should generally be preferred.

---

# Future Evolution

These principles are expected to remain stable.

Changes to these principles represent significant architectural changes and shall require an accepted ADR.

---

# Summary

The principles defined in this document establish the engineering philosophy of django-mcms.

The framework is designed around structured data, clear architectural layers, modular packages, stable public APIs, renderer independence, and comprehensive documentation.

Every implementation decision should reinforce these principles and contribute to a framework that remains maintainable, extensible, predictable, and approachable throughout its lifetime.
