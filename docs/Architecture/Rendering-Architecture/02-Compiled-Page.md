# Compiled Page

**Project:** django-mcms

**Documentation Version:** 0.1.0

**Status:** Draft

**Applies To:** mcms-rendering

**Author:** 7th Pixel Studio

---

# Purpose

This document defines the Compiled Page artifact within the django-mcms Rendering Architecture.

A Compiled Page is the immutable output of the Content Compilation process and the primary content input consumed by the Rendering Engine.

Compiled Pages provide a fully resolved, renderer-independent representation of authored content.

---

# Scope

This document defines:

- Compiled Pages
- Structure
- Responsibilities
- Immutability
- Determinism
- Validation
- Serialization

Implementation details are intentionally excluded.

---

# Design Philosophy

A Compiled Page represents resolved authored content.

It is independent of presentation, rendering technology, storage, and transport mechanisms.

Its purpose is to provide a deterministic input to the Rendering Engine.

---

# What is a Compiled Page?

A Compiled Page is an immutable, validated artifact produced by the Content Compilation process.

It contains the fully resolved semantic structure of an addressable Content Document.

A Compiled Page contains no rendering implementation details.

---

# Responsibilities

A Compiled Page is responsible for containing:

- Resolved Component Instances
- Resolved authored content
- Resolved metadata
- Resolved localization
- Resolved relationships
- Structural hierarchy

A Compiled Page shall not contain presentation logic.

---

# Structure

A Compiled Page is conceptually represented as a semantic tree.

Each node within the tree represents a resolved Component Instance.

The tree defines structure rather than presentation.

---

# Component Tree

The Component Tree represents the complete semantic organization of the page.

Every Component Instance has been validated and resolved during Content Compilation.

No additional Component resolution occurs during rendering.

---

# Metadata

A Compiled Page contains resolved metadata required for rendering.

Examples include:

- Page metadata
- Navigation metadata
- SEO metadata
- Publishing metadata

Metadata is renderer-independent.

---

# Relationships

All Content Document relationships shall be resolved before the Compiled Page is produced.

Renderers consume resolved relationships without performing additional lookup.

---

# Localization

Localized values are fully resolved within the Compiled Page.

The Rendering Engine performs no localization.

---

# Validation

Compiled Pages are assumed to be valid.

The Rendering Engine shall not repeat Content Schema validation.

Validation is completed during Content Compilation.

---

# Immutability

Compiled Pages are immutable.

Modification of a Compiled Page is prohibited.

Changes require recompilation from the originating Content Document revision.

---

# Determinism

Identical Content Documents compiled under identical framework conditions shall always produce identical Compiled Pages.

Deterministic compilation supports reproducible rendering, caching, and testing.

---

# Serialization

Compiled Pages remain independent of serialization format.

Possible representations include:

- In-memory objects
- JSON
- Binary formats
- Cache entries

Serialization does not alter the architectural meaning of the artifact.

---

# Storage Independence

Compiled Pages are independent of persistence mechanisms.

Applications may cache, persist, or transmit Compiled Pages without changing their semantics.

---

# Relationship to Content Documents

Compiled Pages are generated from Content Documents through the Content Compilation process.

They are derived artifacts and do not replace the originating Content Documents.

---

# Relationship to Components

Compiled Pages contain resolved Component Instances organized into a semantic Component Tree.

They do not reference unresolved Component Definitions.

---

# Relationship to Compiled Design

Compiled Pages describe **what** should be presented.

Compiled Design describes **how** it should appear.

Both artifacts remain independent until consumed by the Rendering Engine.

---

# Relationship to the Rendering Engine

The Rendering Engine consumes Compiled Pages as immutable inputs.

Rendering does not modify the Compiled Page.

---

# Architectural Flow

```text
Content Document
        │
        ▼
Content Compilation
        │
        ▼
Compiled Page
        │
        ├──────────────┐
        ▼              │
Compiled Design        │
        └──────┬───────┘
               ▼
      Rendering Engine
               │
               ▼
      Rendered Artifact
```

---

# Extensibility

Future framework revisions may extend the information contained within a Compiled Page while preserving its immutable and renderer-independent nature.

Applications may introduce additional compiled metadata through documented extension points.

---

# Summary

The Compiled Page is the immutable semantic representation of authored content within django-mcms.

Produced by the Content Compilation process, it contains fully resolved Component Instances, metadata, localization, and relationships while remaining independent of presentation technologies.

By separating semantic content from visual design and rendering, the Compiled Page provides a stable foundation for deterministic rendering, efficient caching, renderer interoperability, and future extensibility across the django-mcms platform.
