# Content Documents

**Project:** django-mcms

**Documentation Version:** 0.1.0

**Status:** Draft

**Applies To:** mcms-content

**Author:** 7th Pixel Studio

---

# Purpose

This document defines the architecture of Content Documents within the django-mcms Content subsystem.

Content Documents are the primary authored artifacts of the platform. They describe structured information independently of presentation, design, rendering technology, or storage implementation.

---

# Scope

This document defines:

- Content Documents
- Document Responsibilities
- Document Structure
- Identity
- Metadata
- Lifecycle
- Serialization
- Validation
- Immutability

Implementation details are intentionally excluded.

---

# Design Philosophy

Content Documents describe **what information exists**, not how that information should be presented.

They are independent of:

- Components
- Design Documents
- Renderers
- Storage technologies
- Serialization formats

Content Documents remain focused solely on authored information.

---

# What is a Content Document?

A Content Document is the authoritative representation of authored information within django-mcms.

It contains structured content together with the metadata required to manage that content throughout its lifecycle.

A Content Document is renderer-independent.

Its purpose is to provide validated input to the Content Compilation process.

---

# Responsibilities

A Content Document is responsible for defining:

- Structured content
- Metadata
- Component references
- Relationships
- Localization
- Version information
- Authoring state

Additional responsibilities may be introduced through future revisions of the Content Architecture.

---

# Identity

Every Content Document shall possess a stable identity.

Identity enables:

- Version history
- Relationships
- References
- Routing
- Publishing workflows

Identity remains independent of presentation and storage implementation.

---

# Metadata

Content Documents contain metadata describing the authored resource.

Typical metadata may include:

- Identifier
- Title
- Slug
- Author
- Creation timestamp
- Modification timestamp
- Publication status
- Tags
- Categories

Applications may extend metadata through documented extension points.

---

# Content Structure

Content Documents contain structured fields.

Field definitions are governed by the Content Schema.

Field values may include:

- Primitive values
- Collections
- Nested objects
- References
- Component instances

The Content Document defines data only.

Presentation remains the responsibility of Components and the Design System.

---

# Component References

Content Documents reference Components to describe the semantic structure of a page or other content resource.

Components determine:

- Structure
- Supported content
- Composition

Content Documents provide the authored values consumed by those Components.

---

# Relationships

Content Documents may reference other resources.

Examples include:

- Other Content Documents
- Media
- Taxonomies
- External resources

Relationship resolution occurs during Content Compilation.

---

# Localization

Content Documents may contain localized content.

Localization remains part of the Content subsystem.

Localization resolution occurs during Content Compilation before rendering begins.

---

# Versioning

Content Documents participate in the versioning lifecycle.

Typical states include:

- Draft
- Review
- Published
- Scheduled
- Archived

Versioning behavior is defined separately within the Content Architecture.

---

# Serialization

Content Documents remain independent of serialization format.

Possible representations include:

- JSON
- YAML
- TOML
- Database records
- XML

Serialization is an implementation concern.

Applications may adopt any supported representation.

---

# Storage Independence

Content Documents remain independent of storage technology.

Possible implementations include:

- PostgreSQL
- SQLite
- MySQL
- Remote services
- Static files

The architectural model remains unchanged regardless of storage implementation.

---

# Validation

Before compilation, every Content Document shall be validated.

Validation includes:

- Schema validation
- Required fields
- Relationship integrity
- Component compatibility
- Localization integrity
- Metadata validation

Compilation shall not proceed if validation fails.

---

# Immutability

Published Content Documents should be treated as immutable authored artifacts.

Changes to published content produce new document revisions rather than modifying historical revisions.

This preserves audit history and supports deterministic compilation.

---

# Lifecycle

The conceptual lifecycle of a Content Document is:

```text
Authoring
        │
        ▼
Validation
        │
        ▼
Versioning
        │
        ▼
Content Compilation
        │
        ▼
Compiled Page
```

Each stage has a single responsibility.

---

# Relationship to Components

Content Documents reference Components but do not define Component behavior.

Components remain responsible for semantic structure and rendering contracts.

---

# Relationship to the Design System

Content Documents remain independent of design.

Visual appearance is introduced only after Content Compilation through the Design System and Rendering Engine.

---

# Relationship to the Rendering Engine

The Rendering Engine consumes Compiled Pages rather than authored Content Documents.

Content authoring concerns are resolved before rendering begins.

---

# Extensibility

Applications may introduce additional metadata, field types, and document capabilities through documented extension points.

Future revisions of the Content Architecture may expand the Content Document model while preserving backwards compatibility where practical.

---

# Architectural Flow

```text
Content Schema
        │
        ▼
Content Document
        │
        ▼
Validation
        │
        ▼
Content Compilation
        │
        ▼
Compiled Page
        │
        ▼
Rendering Engine
        │
        ▼
Presentation
```

---

# Summary

Content Documents are the authoritative authored artifacts of the django-mcms Content subsystem.

They define structured information independently of presentation, design, rendering technology, storage, and serialization.

Validated Content Documents are compiled into immutable Compiled Pages, providing a clear separation between authoring and presentation while supporting deterministic rendering, versioning, localization, and future extensibility.
