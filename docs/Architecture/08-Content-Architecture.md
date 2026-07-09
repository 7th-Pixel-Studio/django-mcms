# Content Architecture

**Project:** django-mcms

**Documentation Version:** 0.1.0

**Status:** Draft

**Applies To:** mcms-content

**Author:** 7th Pixel Studio

---

# Purpose

This document defines the architectural role of the Content subsystem within django-mcms.

The Content subsystem is responsible for managing authored information independently of presentation, design, and rendering technologies.

This document establishes the philosophy and responsibilities of the Content Architecture. Detailed specifications are defined in the accompanying Content Architecture documents.

---

# Scope

This document introduces:

- Content
- Content Documents
- Content Structure
- Content Compilation
- Content Independence
- Content Validation
- Content Versioning
- Content Relationships

Implementation details are intentionally excluded.

---

# Design Philosophy

Content describes **what information exists**, not how it should be presented.

Content remains independent of:

- Components
- Design Systems
- Renderers
- Storage technologies
- Serialization formats

Presentation concerns are introduced only after content has been compiled.

---

# Architectural Position

The Content subsystem is responsible for authored information.

```text
Authoring
        │
        ▼
Content Documents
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
        ├──────────────┐
        ▼              │
Compiled Design        │
        └──────┬───────┘
               ▼
      Rendering Engine
               │
               ▼
         Presentation
```

Content contributes one of the immutable compiled artifacts consumed by the Rendering Engine.

---

# What is Content?

Content represents structured information authored within the CMS.

Examples include:

- Pages
- Articles
- Blog Posts
- Products
- Events
- Documents
- Media References

Content is independent of visual presentation.

---

# Content Documents

A Content Document is a structured representation of authored information.

It may include:

- Fields
- Relationships
- Metadata
- Localization
- Versioning
- Component references

Content Documents are renderer-independent.

---

# Content Structure

Content is composed of structured fields.

Field types may include:

- Text
- Rich Text
- Numbers
- Dates
- Boolean values
- References
- Collections
- Media
- Nested objects

Additional field types may be introduced in future revisions.

---

# Component References

Content Documents may reference Components.

Components define how Content is structured for presentation.

Content does not contain renderer-specific markup.

Instead, it references semantic Component definitions.

---

# Content Compilation

Content Compilation transforms authored Content Documents into immutable Compiled Pages.

Compilation resolves:

- Component references
- Relationships
- Localized values
- Validation
- Structural integrity

Compiled Pages are renderer-independent.

---

# Validation

Content validation includes:

- Schema validation
- Required fields
- Relationship integrity
- Data types
- Component compatibility
- Localization integrity

Invalid Content Documents shall prevent successful compilation.

---

# Versioning

Content Documents should support versioning.

Version history enables:

- Drafts
- Publishing workflows
- Rollback
- Audit history

Versioning behaviour is defined separately.

---

# Localization

Content Architecture shall support localization.

Localized values remain part of the Content subsystem and are resolved during compilation.

Renderers consume already-resolved localized content.

---

# Relationships

Content Documents may reference:

- Other Content Documents
- Media
- Taxonomies
- Components

Relationship resolution occurs during Content Compilation.

---

# Storage Independence

The Content subsystem shall remain independent of storage technology.

Possible storage implementations include:

- PostgreSQL
- SQLite
- MySQL
- Remote APIs
- Static files

Storage implementation shall not affect the Content Architecture.

---

# Serialization Independence

Content Documents shall remain independent of serialization format.

Possible representations include:

- JSON
- YAML
- TOML
- Database records
- XML

Serialization is an implementation concern.

---

# Extensibility

Applications may introduce new Content types without modifying existing architectural subsystems.

Custom Content types shall participate in validation, compilation, and rendering through documented extension points.

---

# Relationship to Component Architecture

Content references Components to describe semantic structure.

Components define presentation structure but do not own authored content.

---

# Relationship to the Design System

Content remains independent of design.

Design is applied only after Content has been compiled.

---

# Relationship to the Rendering Engine

The Rendering Engine consumes Compiled Pages.

The Rendering Engine does not consume authored Content Documents directly.

---

# Relationship to the Visual Editor

The Visual Editor operates on Content Documents during authoring.

Live preview is generated by compiling Content Documents into Compiled Pages before invoking the Rendering Engine.

---

# Future Documents

The Content Architecture is further defined by:

- Content Documents
- Page Model
- Routing
- Content Schema
- Content Compilation
- Versioning
- Localization

---

# Summary

The Content subsystem is responsible for managing authored information independently of presentation and rendering technologies.

By compiling validated Content Documents into immutable Compiled Pages, django-mcms separates authoring from presentation while enabling deterministic rendering, flexible storage, multiple renderers, and powerful editing experiences.

Content Architecture forms one of the core architectural pillars of django-mcms, complementing Component Architecture, the Design System, and the Rendering Engine to create a modular, extensible, and renderer-independent platform.
