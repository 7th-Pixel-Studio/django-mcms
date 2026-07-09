# Taxonomies

**Project:** django-mcms

**Documentation Version:** 0.1.0

**Status:** Draft

**Applies To:** mcms-content

**Author:** 7th Pixel Studio

---

# Purpose

This document defines the Taxonomy Architecture within the django-mcms Content subsystem.

Taxonomies provide reusable classification systems for organizing, categorizing, and discovering authored content while remaining independent of rendering, storage, and presentation technologies.

---

# Scope

This document defines:

- Taxonomies
- Taxonomy Terms
- Classification
- Hierarchies
- Relationships
- Metadata
- Versioning
- Validation

Implementation details are intentionally excluded.

---

# Design Philosophy

Taxonomies classify authored content.

They describe organizational relationships without affecting the identity, structure, or presentation of the classified resources.

Taxonomies remain independent of rendering technologies.

---

# What is a Taxonomy?

A Taxonomy is a reusable classification system.

A Taxonomy defines a collection of Taxonomy Terms used to classify Content Documents and other supported content resources.

Examples include:

- Categories
- Tags
- Topics
- Departments
- Product Categories
- Documentation Sections
- Skills
- Regions

Applications may define additional taxonomy types.

---

# What is a Taxonomy Term?

A Taxonomy Term is an individual classification within a Taxonomy.

Terms possess their own identity and metadata independent of the resources they classify.

---

# Responsibilities

The Taxonomy subsystem is responsible for:

- Classification
- Taxonomy identity
- Term identity
- Relationships
- Metadata
- Validation
- Versioning

Taxonomies shall not participate in rendering.

---

# Identity

Every Taxonomy and Taxonomy Term shall possess a stable logical identity.

Identity remains independent of:

- Display names
- Storage implementation
- Rendering technology

---

# Metadata

Taxonomies and Taxonomy Terms may expose metadata including:

- Name
- Slug
- Description
- Summary
- Icons
- Custom metadata

Applications may extend metadata through documented extension points.

---

# Classification

Content Documents may reference one or more Taxonomy Terms.

Classification organizes content without altering the underlying Content Document.

Multiple Taxonomies may classify the same Content Document simultaneously.

---

# Hierarchies

A Taxonomy may define hierarchical relationships between its Terms.

Hierarchy is optional.

Flat and hierarchical Taxonomies are equally supported.

Hierarchy behavior is defined by the Taxonomy rather than the framework.

---

# Relationships

Taxonomy Terms may relate to:

- Content Documents
- Other Taxonomy Terms
- Media Resources
- Other supported content resources

Relationship resolution occurs during Content Compilation.

---

# Validation

Validation includes:

- Identity integrity
- Hierarchy integrity
- Relationship integrity
- Metadata consistency
- Duplicate detection

Only valid Taxonomies and Terms participate in Content Compilation.

---

# Versioning

Taxonomies participate in the Versioning Architecture.

Changes create new immutable revisions while preserving stable logical identities.

---

# Content Compilation

The Content Compiler resolves Taxonomy references into fully resolved classifications within the Compiled Page.

Renderers consume resolved Taxonomy information without performing additional lookup.

---

# Relationship to Content Documents

Content Documents reference Taxonomy Terms for classification.

Taxonomies organize authored content but do not define its structure or presentation.

---

# Relationship to Media

Media Resources may also be classified using Taxonomy Terms where appropriate.

This enables consistent organization across different types of authored resources.

---

# Relationship to the Rendering Engine

The Rendering Engine receives already-resolved Taxonomy information within the Compiled Page.

Rendering performs no taxonomy resolution.

---

# Architectural Flow

```text
Taxonomy
      │
      ▼
Taxonomy Terms
      │
      ▼
Content Classification
      │
      ▼
Content Compilation
      │
      ▼
Compiled Page
      │
      ▼
Rendering Engine
```

---

# Extensibility

Applications may introduce additional taxonomy types, metadata, hierarchy models, validation rules, and classification strategies through documented extension points.

Extensions shall preserve stable identities and deterministic classification behavior.

---

# Summary

The Taxonomy Architecture provides a flexible and reusable classification system for django-mcms.

By treating Taxonomies and Taxonomy Terms as first-class architectural artifacts with stable identities, metadata, versioning, and relationships, the framework supports a wide range of organizational models while remaining independent of rendering, storage, and presentation technologies.

Taxonomies enable consistent discovery and organization of authored resources without coupling classification to content structure or visual presentation.
