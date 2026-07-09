# Localization

**Project:** django-mcms

**Documentation Version:** 0.1.0

**Status:** Draft

**Applies To:** mcms-content

**Author:** 7th Pixel Studio

---

# Purpose

This document defines the Localization Architecture within the django-mcms Content subsystem.

Localization enables Content Documents to provide locale-specific variations while preserving a stable logical identity and remaining independent of rendering technologies.

---

# Scope

This document defines:

- Localization
- Locales
- Localized Content
- Fallback Resolution
- Inheritance
- Validation
- Localization Compilation

Implementation details are intentionally excluded.

---

# Design Philosophy

Localization represents variations of authored content for different locales.

Localization is an authoring concern.

Rendering consumes already-resolved localized content and performs no localization.

---

# What is Localization?

Localization is the process of providing locale-specific variations of a Content Document.

Localized variants share the same logical identity while allowing authored differences appropriate to each locale.

---

# What is a Locale?

A Locale identifies a specific localized variant of authored content.

Locales may represent:

- Languages
- Regions
- Countries
- Organizations
- Tenants
- Other implementation-defined contexts

The framework does not restrict localization to human languages.

---

# Responsibilities

The Localization subsystem is responsible for:

- Locale management
- Localized content
- Fallback resolution
- Localization inheritance
- Localization validation

Localization shall not participate in rendering.

---

# Localized Content

Localized Content represents authored values specific to a particular Locale.

Localized variants may override any content permitted by the associated Content Schema.

Unchanged values may be inherited from another variant.

---

# Inheritance

Localized variants inherit authored values from a parent variant unless explicitly overridden.

This minimizes duplication while preserving consistent content across locales.

Inheritance behavior shall be deterministic.

---

# Fallback Resolution

When a requested localized value is unavailable, the Localization subsystem resolves an appropriate fallback.

Fallback strategies are application-defined but should remain deterministic.

Typical strategies include:

- Parent locale
- Default locale
- System locale

Fallback resolution occurs before Content Compilation completes.

---

# Validation

Localization validation includes:

- Locale integrity
- Override compatibility
- Schema conformance
- Fallback consistency
- Relationship integrity

Compilation shall not proceed if localization validation fails.

---

# Relationships

Localized Content may reference:

- Localized Content Documents
- Shared Media
- Locale-specific Media
- Taxonomies
- Other resources

Relationship resolution occurs during Content Compilation.

---

# Identity

All localized variants share the same logical Content Document identity.

Localization affects authored values rather than resource identity.

---

# Versioning

Localized variants participate in the Versioning Architecture.

Each locale may evolve independently while preserving the shared logical identity of the Content Document.

---

# Content Compilation

Localization resolution occurs during Content Compilation.

The compiler produces a Compiled Page containing fully resolved localized content.

Renderers consume localized content without performing additional localization logic.

---

# Relationship to Content Documents

Localization extends Content Documents by providing locale-specific authored values.

Localized variants remain Content Documents within the same logical content family.

---

# Relationship to Content Schema

All localized variants shall conform to the same Content Schema unless explicitly permitted by future architectural extensions.

---

# Relationship to Routing

Routing may use locale information to resolve the appropriate localized Content Document.

Localization does not alter the logical identity of the underlying content.

---

# Relationship to the Rendering Engine

The Rendering Engine consumes already-resolved localized Compiled Pages.

Localization is completed before rendering begins.

---

# Architectural Flow

```text
Base Content Document
        │
        ▼
Localized Variant
        │
        ▼
Localization Resolution
        │
        ▼
Resolved Content
        │
        ▼
Content Compilation
        │
        ▼
Compiled Page
```

---

# Extensibility

Applications may define custom locale types, fallback strategies, inheritance policies, and localization metadata through documented extension points.

Extensions shall preserve deterministic localization behavior.

---

# Summary

The Localization Architecture enables django-mcms to support locale-specific variations of authored content while preserving a stable logical identity.

By treating localization as structured content variation rather than simple translation, the framework supports languages, regional differences, tenant-specific content, and future localization strategies without coupling localization to rendering or presentation.
