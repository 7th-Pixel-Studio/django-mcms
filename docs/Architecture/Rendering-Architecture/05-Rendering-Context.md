# Rendering Context

**Project:** django-mcms

**Documentation Version:** 0.1.0

**Status:** Draft

**Applies To:** mcms-rendering

**Author:** 7th Pixel Studio

---

# Purpose

This document defines the Rendering Context within the django-mcms Rendering Architecture.

The Rendering Context provides the runtime execution environment required by the Rendering Engine and Renderers.

It supplies contextual information for rendering while remaining independent of authored content and design information.

---

# Scope

This document defines:

- Rendering Context
- Runtime Environment
- Responsibilities
- Lifecycle
- Validation
- Diagnostics

Implementation details are intentionally excluded.

---

# Design Philosophy

The Rendering Context represents runtime execution information.

It does not contain authored content or compiled design information.

The Rendering Context exists only for the duration of a rendering operation.

---

# What is the Rendering Context?

The Rendering Context is an ephemeral runtime object that supplies execution information required by the Rendering Pipeline.

It enables deterministic rendering without coupling Renderers to external runtime dependencies.

---

# Responsibilities

The Rendering Context is responsible for providing:

- Runtime metadata
- Rendering configuration
- Active route information
- Active locale
- Environment information
- Renderer configuration
- Asset manifests
- Request information (where applicable)

The Rendering Context shall not contain authored content.

---

# Runtime Information

The Rendering Context may include runtime information such as:

- Active route
- Active locale
- Request metadata
- Rendering target
- Environment configuration
- Renderer options

Applications may extend runtime information through documented extension points.

---

# Authored Content

Authored content shall remain exclusively within the Compiled Page.

The Rendering Context shall not duplicate or replace authored content.

---

# Design Information

Design information shall remain exclusively within the Compiled Design.

The Rendering Context shall not contain Design Tokens, Design Specifications, or other authored design data.

---

# Request Information

Where rendering occurs in response to an incoming request, request-specific information may be included in the Rendering Context.

Examples include:

- Request method
- Host information
- Query parameters
- Headers
- Session metadata

Applications determine which request information is exposed to Renderers.

---

# Asset Information

The Rendering Context may provide references to runtime asset manifests, bundles, or deployment-specific resources.

Asset information is runtime metadata and not part of the authored design.

---

# Lifecycle

The Rendering Context is created immediately before Rendering Pipeline execution.

It exists only for the duration of the rendering process and is discarded once rendering completes.

The Rendering Context is not persisted.

---

# Validation

The Rendering Engine validates the Rendering Context before renderer execution.

Validation includes:

- Configuration integrity
- Renderer compatibility
- Runtime consistency

Validation does not include authored content validation.

---

# Diagnostics

Rendering Context validation may produce Rendering Diagnostics.

Diagnostics communicate runtime configuration issues independently of the Rendered Artifact.

---

# Determinism

The Rendering Context shall provide deterministic runtime information.

Given identical compiled artifacts and identical runtime configuration, the Rendering Context shall be identical.

---

# Relationship to Compiled Page

The Rendering Context references the Compiled Page but does not modify or duplicate it.

The Compiled Page remains the sole source of authored content.

---

# Relationship to Compiled Design

The Rendering Context references the Compiled Design but does not modify or duplicate it.

The Compiled Design remains the sole source of authored visual design.

---

# Relationship to the Rendering Engine

The Rendering Engine creates and manages the Rendering Context.

Renderers consume the Rendering Context but do not own its lifecycle.

---

# Relationship to Renderers

Renderers use the Rendering Context to obtain runtime execution information.

Renderers shall not depend on external runtime state outside the Rendering Context.

---

# Architectural Flow

```text
Compiled Page
        │
        ├──────────────┐
        ▼              │
Compiled Design        │
        │              │
        └──────┬───────┘
               ▼
      Rendering Context
               │
               ▼
      Rendering Engine
               │
               ▼
           Renderer
               │
               ▼
      Rendered Artifact
```

---

# Extensibility

Applications may extend the Rendering Context with additional runtime metadata through documented extension points.

Extensions shall preserve the separation between runtime information, authored content, and compiled design.

---

# Summary

The Rendering Context provides the runtime execution environment for the django-mcms Rendering Architecture.

By separating runtime information from immutable compiled artifacts, the Rendering Context enables deterministic rendering, renderer independence, and flexible runtime configuration while preserving clear architectural boundaries between authoring, design, and execution.
