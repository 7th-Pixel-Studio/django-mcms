# Content Schema

**Project:** django-mcms

**Documentation Version:** 0.1.0

**Status:** Draft

**Applies To:** mcms-content

**Author:** 7th Pixel Studio

---

# Purpose

This document defines the Content Schema of django-mcms.

The Content Schema specifies the rules that govern the structure, validation, and semantics of Content Documents.

It provides a renderer-independent and storage-independent definition of valid authored content.

---

# Scope

This document defines:

- Content Schemas
- Field Definitions
- Data Types
- Constraints
- Relationships
- Validation
- Extensibility

Implementation details are intentionally excluded.

---

# Design Philosophy

A Content Schema defines **what constitutes valid content**.

It specifies the structure of Content Documents without prescribing how that content is stored, edited, or rendered.

Content Schemas remain independent of Components, the Design System, Renderers, and storage technologies.

---

# What is a Content Schema?

A Content Schema is a formal specification that defines the structure and validation rules for a Content Document.

Every Content Document shall conform to exactly one Content Schema.

---

# Responsibilities

A Content Schema is responsible for defining:

- Available fields
- Field data types
- Required fields
- Validation rules
- Relationships
- Default values
- Field constraints

A Content Schema shall not define presentation or rendering behavior.

---

# Field Definitions

A Field Definition describes an individual piece of authored information.

Each Field Definition specifies:

- Identifier
- Name
- Data type
- Cardinality
- Required status
- Default value
- Validation constraints

Field Definitions are immutable within a schema revision.

---

# Data Types

The framework shall support a core set of field data types.

Examples include:

- Text
- Rich Text
- Integer
- Decimal
- Boolean
- Date
- Date-Time
- Time
- Enumeration
- Object
- Collection
- Reference
- Media
- Component Instance

Future framework revisions may introduce additional data types.

---

# Constraints

Field Definitions may define constraints.

Examples include:

- Required
- Minimum length
- Maximum length
- Numeric ranges
- Pattern matching
- Enumeration membership
- Uniqueness

Constraints are validated before Content Compilation.

---

# Relationships

Schemas may define relationships between Content Documents.

Relationship types may include:

- One-to-One
- One-to-Many
- Many-to-One
- Many-to-Many

Relationship resolution occurs during Content Compilation.

---

# Component Instances

A schema may include fields containing Component Instances.

Component Instances define the semantic structure through which authored content is presented.

The schema validates that referenced Component Definitions are compatible with the field.

---

# Inheritance

Content Schemas may extend other Content Schemas.

Derived schemas inherit field definitions while introducing additional fields or constraints.

Inheritance shall preserve backwards compatibility wherever practical.

---

# Validation

Validation shall ensure:

- Schema conformance
- Data type correctness
- Constraint satisfaction
- Relationship integrity
- Component compatibility

Only valid Content Documents may proceed to Content Compilation.

---

# Schema Evolution

Content Schemas are expected to evolve over time.

Schema evolution should preserve compatibility where practical through versioning and migration strategies.

Breaking changes should require a new schema version.

---

# Storage Independence

Content Schemas remain independent of database implementation.

Storage systems map schema definitions to their own persistence mechanisms.

---

# Serialization Independence

Content Schemas remain independent of serialization formats.

Schemas may be represented using various implementation-specific formats without changing their architectural meaning.

---

# Extensibility

Applications may define custom field types and validation rules through documented extension contracts.

Custom extensions shall participate in the same validation lifecycle as framework-defined schema elements.

---

# Relationship to Content Documents

Content Documents are authored according to a Content Schema.

The schema defines the rules.

The Content Document provides the authored values.

---

# Relationship to Components

Content Schemas may reference Component Definitions through Component Instance fields.

Components define semantic structure.

Schemas validate structural compatibility.

---

# Relationship to Content Compilation

The Content Compilation process assumes that every Content Document conforms to its associated Content Schema.

Schema validation is completed before compilation begins.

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
```

---

# Summary

The Content Schema defines the formal rules governing authored content within django-mcms.

By separating structural validation from authoring, storage, and presentation concerns, the Content Schema provides a stable foundation for deterministic compilation, extensibility, and long-term maintainability across the Content subsystem.
