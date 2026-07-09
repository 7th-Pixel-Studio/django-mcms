# Routing

**Project:** django-mcms

**Documentation Version:** 0.1.0

**Status:** Draft

**Applies To:** mcms-content

**Author:** 7th Pixel Studio

---

# Purpose

This document defines the Routing Architecture within the django-mcms Content subsystem.

Routing is responsible for resolving an incoming route to an addressable Content Document.

Routing remains independent of rendering, presentation, storage, and transport technologies.

---

# Scope

This document defines:

- Routes
- Route Resolution
- Addressability
- Route Metadata
- Route Validation
- Route Relationships
- Route Lifecycle

Implementation details are intentionally excluded.

---

# Design Philosophy

Routing identifies **which Content Document should be resolved**.

Routing does not determine:

- Presentation
- Components
- Design
- Rendering
- Storage

These concerns belong to other architectural subsystems.

---

# What is a Route?

A Route is an addressable identifier that resolves to a Content Document.

Routes provide a stable mechanism for locating authored content independently of rendering technology.

---

# Responsibilities

The Routing subsystem is responsible for:

- Route resolution
- Route validation
- Route uniqueness
- Route metadata
- Route aliases
- Redirect management

Routing shall not participate in rendering.

---

# Addressability

Only addressable Content Documents participate in routing.

Addressability enables:

- Navigation
- Linking
- Discovery
- Search indexing

Applications may define additional addressable resource types.

---

# Route Identity

Every Route shall possess a unique identity within its routing scope.

Multiple Routes may resolve to the same Content Document when aliases or localization are supported.

---

# Route Metadata

Routes may expose metadata including:

- Canonical route
- Aliases
- Localization
- Priority
- Redirect behavior

Metadata supports routing without affecting content identity.

---

# Route Resolution

Route resolution transforms an incoming route into an addressable Content Document.

Conceptually:

```text
Incoming Route
        │
        ▼
Route Resolution
        │
        ▼
Content Document
```

Successful resolution does not initiate rendering.

---

# Aliases

A Content Document may be associated with multiple Routes.

Aliases provide alternative identifiers while preserving a single Content Document identity.

Applications may define policies governing canonical routes.

---

# Redirects

Routing may support redirects between Routes.

Redirect behavior is a routing concern rather than a rendering concern.

Redirects do not modify Content Documents.

---

# Localization

Localized Routes may resolve to localized Content Documents.

Localization affects route resolution but does not alter the logical identity of the underlying content.

---

# Validation

The Routing subsystem shall validate:

- Route uniqueness
- Alias integrity
- Redirect integrity
- Localization consistency
- Canonical route integrity

Invalid routes shall not participate in route resolution.

---

# Route Lifecycle

The conceptual routing lifecycle is:

```text id="9i4o5e"
Incoming Route
        │
        ▼
Validation
        │
        ▼
Resolution
        │
        ▼
Content Document
        │
        ▼
Content Compilation
```

Rendering begins only after successful compilation.

---

# Independence

Routing remains independent of:

- Components
- Design Documents
- Compiled Design
- Rendering Engine
- Renderer implementations
- Storage technologies

This separation preserves a clear boundary between resource discovery and presentation.

---

# Relationship to the Page Model

Pages are one category of addressable Content Document.

Routing operates on addressable Content Documents rather than Page-specific implementations.

---

# Relationship to Content Documents

Routes resolve to Content Documents.

Content Documents define authored information.

Routing provides access to those documents.

---

# Relationship to Content Compilation

Successful route resolution provides the Content Document that is supplied to the Content Compilation process.

Routing does not participate in compilation.

---

# Relationship to the Rendering Engine

The Rendering Engine operates only after a Compiled Page has been produced.

Routing does not invoke Renderers directly.

---

# Extensibility

Applications may introduce additional route types, resolution strategies, and routing metadata through documented extension points.

All routing extensions shall preserve deterministic route resolution.

---

# Architectural Flow

```text id="2zw5e3"
Incoming Route
        │
        ▼
Route Resolution
        │
        ▼
Content Document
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

# Summary

The Routing subsystem provides deterministic resolution of addressable Content Documents while remaining independent of rendering and presentation technologies.

By separating route resolution from content compilation and rendering, django-mcms maintains clear architectural boundaries, enabling multiple rendering targets, flexible routing strategies, and long-term extensibility without coupling resource discovery to presentation.
