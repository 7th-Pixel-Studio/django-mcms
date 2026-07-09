# Versioning

**Project:** django-mcms

**Documentation Version:** 0.1.0

**Status:** Draft

**Applies To:** mcms-content

**Author:** 7th Pixel Studio

---

# Purpose

This document defines the Versioning Architecture within the django-mcms Content subsystem.

Versioning manages the evolution of Content Documents throughout their authoring lifecycle while preserving historical integrity and supporting deterministic compilation.

---

# Scope

This document defines:

- Content Versions
- Revision History
- Version States
- Publishing
- Rollback
- Audit History
- Version Relationships

Implementation details are intentionally excluded.

---

# Design Philosophy

Versioning is an authoring concern.

Versioning manages changes to Content Documents.

Compilation consumes a specific Content Document revision without participating in version management.

---

# What is Versioning?

Versioning is the process of managing successive revisions of a Content Document.

Each revision represents an immutable snapshot of authored content at a particular point in time.

---

# Responsibilities

The Versioning subsystem is responsible for:

- Revision creation
- Revision history
- Publishing state
- Scheduling
- Rollback
- Audit history
- Version metadata

Versioning shall not participate in rendering or content compilation.

---

# Revision Identity

Every revision shall possess a unique revision identifier.

Multiple revisions may belong to the same logical Content Document.

The logical identity of the Content Document remains stable across revisions.

---

# Revision States

A revision may exist in one of several authoring states.

Examples include:

- Draft
- Review
- Approved
- Scheduled
- Published
- Archived

Applications may introduce additional states through documented extension points.

---

# Publishing

Publishing selects a specific revision as the active revision for production use.

Publishing does not modify the underlying revision.

Instead, it changes which revision is considered active for production routing.

---

# Scheduling

A revision may be scheduled for future publication.

Scheduling affects revision availability but does not modify the revision itself.

---

# Rollback

Rollback restores a previously published revision as the active revision.

Rollback does not alter historical revisions.

Instead, it updates the active revision selection.

---

# Audit History

Versioning maintains a complete audit history.

Audit information may include:

- Author
- Timestamp
- Change summary
- Publishing events
- State transitions

Audit history preserves the evolution of authored content.

---

# Immutability

Every revision shall be immutable.

Editing a published or historical revision creates a new revision rather than modifying an existing one.

This preserves deterministic history and reproducible compilation.

---

# Determinism

Compilation of a specific revision shall always produce the same Compiled Page when performed with identical framework configuration.

Versioning supports deterministic compilation by preserving immutable revision history.

---

# Validation

Revisions shall be validated before publication.

Validation includes:

- Schema validation
- Metadata validation
- Relationship integrity
- Publishing compatibility

Only valid revisions may become active.

---

# Relationship to Content Documents

Versioning manages revisions of Content Documents.

The Content Document provides the logical identity.

Revisions provide immutable snapshots of authored content.

---

# Relationship to Routing

Routing resolves the active published revision of an addressable Content Document unless another revision is explicitly requested for preview purposes.

---

# Relationship to Content Compilation

The Content Compiler operates on a specific revision.

The compiler remains unaware of authoring workflows or publishing state.

---

# Relationship to the Rendering Engine

The Rendering Engine consumes the Compiled Page produced from a selected revision.

Rendering does not participate in version management.

---

# Lifecycle

The conceptual revision lifecycle is:

```text
Authoring
        │
        ▼
Draft Revision
        │
        ▼
Validation
        │
        ▼
Review
        │
        ▼
Approved
        │
        ▼
Published
        │
        ▼
Archived
```

Rollback may reactivate any previously published revision without modifying its historical state.

---

# Extensibility

Applications may introduce custom revision states, publishing workflows, approval processes, and audit metadata through documented extension points.

Extensions shall preserve immutable revision history.

---

# Summary

Versioning provides immutable revision management for Content Documents throughout their authoring lifecycle.

By separating version management from compilation and rendering, django-mcms preserves deterministic builds, complete audit history, flexible publishing workflows, and long-term maintainability while allowing the Content Compiler and Rendering Engine to remain focused solely on their respective responsibilities.
