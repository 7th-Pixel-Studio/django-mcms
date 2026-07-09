# Caching

**Project:** django-mcms

**Documentation Version:** 0.1.0

**Status:** Draft

**Applies To:** mcms-rendering

**Author:** 7th Pixel Studio

---

# Purpose

This document defines the Caching Architecture within django-mcms.

Caching improves performance by storing reusable derived artifacts while preserving deterministic behavior and architectural independence.

Caching is an optimization layer and is not required for the correct operation of the framework.

---

# Scope

This document defines:

- Cacheable Artifacts
- Cache Layers
- Cache Invalidation
- Determinism
- Cache Independence

Implementation details are intentionally excluded.

---

# Design Philosophy

Caching stores derived artifacts rather than authored content.

Caches improve performance without changing application behavior.

The framework shall operate correctly whether caching is enabled or disabled.

---

# Responsibilities

The Caching subsystem is responsible for:

- Storing reusable artifacts
- Retrieving reusable artifacts
- Cache invalidation
- Cache lifecycle management

Caching shall not modify authored content or compiled artifacts.

---

# Cacheable Artifacts

Applications may cache immutable artifacts produced during processing.

Typical cacheable artifacts include:

- Compiled Pages
- Compiled Designs
- Asset Manifests
- Rendered Artifacts

Additional cache layers may be introduced through documented extension points.

---

# Cache Layers

Caching may occur at multiple independent layers.

Conceptually:

```text
Content Documents
        │
        ▼
Compiled Page
        │
        ▼
Compiled Page Cache


Design Documents
        │
        ▼
Compiled Design
        │
        ▼
Compiled Design Cache


Asset Resolution
        │
        ▼
Asset Manifest
        │
        ▼
Asset Cache


Rendering
        │
        ▼
Rendered Artifact
        │
        ▼
Rendered Artifact Cache
```

Each cache operates independently.

---

# Cache Independence

Cache layers shall not depend upon one another.

Applications may enable or disable individual cache layers independently.

Disabling one cache layer shall not affect the correctness of other layers.

---

# Immutability

Caching relies upon immutable compiled artifacts.

Cache entries shall represent immutable outputs.

Changes to authored content or design produce new compiled artifacts rather than modifying cached entries.

---

# Determinism

Identical inputs shall always produce identical cacheable artifacts.

Deterministic behavior enables reliable cache reuse and reproducible rendering.

---

# Cache Invalidation

Cache invalidation occurs when the inputs used to produce a cached artifact change.

Examples include:

- New Content Document revisions
- New Compiled Designs
- Updated Rendering Assets
- Renderer configuration changes

Applications may implement invalidation strategies appropriate to their deployment environment.

---

# Validation

Cached artifacts shall be validated before reuse where required by the implementation.

Invalid or incompatible cache entries shall be discarded.

---

# Lifecycle

Cache entries may be created, reused, expired, or removed according to application-defined policies.

The framework does not prescribe cache duration or storage mechanisms.

---

# Storage Independence

Cache implementations are outside the scope of this architecture.

Possible implementations include:

- In-memory caches
- File-based caches
- Distributed caches
- Object storage
- CDN caches

Applications may select the implementation most appropriate to their environment.

---

# Relationship to Content Compilation

Compiled Pages produced by Content Compilation are suitable cache candidates due to their immutability.

Content Compilation remains independent of caching.

---

# Relationship to the Design System

Compiled Designs are suitable cache candidates due to their deterministic and immutable nature.

Design Compilation remains independent of caching.

---

# Relationship to Asset Management

Resolved Asset Manifests may be cached to avoid repeated dependency resolution.

Asset resolution remains independent of cache implementation.

---

# Relationship to the Rendering Engine

The Rendering Engine may consume cached artifacts when available.

Rendering behavior shall remain identical regardless of cache usage.

---

# Extensibility

Applications may introduce additional cache layers, storage providers, invalidation strategies, and optimization mechanisms through documented extension points.

Extensions shall preserve deterministic behavior and architectural independence.

---

# Architectural Flow

```text
Content Documents
        │
        ▼
Content Compilation
        │
        ▼
Compiled Page
        │
        ├──────────────► Cache
        ▼
Rendering Engine
        │
        ▼
Rendered Artifact
        │
        └──────────────► Cache
```

---

# Summary

The Caching Architecture provides performance optimization through the storage and reuse of immutable derived artifacts.

By treating caches as optional optimization layers rather than architectural dependencies, django-mcms preserves deterministic behavior, renderer independence, and clear subsystem boundaries while enabling efficient reuse of compiled content, compiled design, asset manifests, and rendered artifacts.
