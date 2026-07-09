# HTML Renderer

**Project:** django-mcms

**Documentation Version:** 0.1.0

**Status:** Draft

**Applies To:** mcms-renderer-html

**Author:** 7th Pixel Studio

---

# Purpose

This document defines the HTML Renderer within the django-mcms Rendering Architecture.

The HTML Renderer is a concrete Renderer implementation that transforms compiled artifacts into HTML documents suitable for delivery through web browsers.

The HTML Renderer serves as the reference implementation of the rendering contracts defined by the framework.

---

# Scope

This document defines:

- HTML Renderer
- Responsibilities
- Rendering Process
- Template Resolution
- Asset Integration
- Progressive Enhancement
- Diagnostics

Implementation details are intentionally excluded.

---

# Design Philosophy

The HTML Renderer produces semantic, standards-compliant HTML from compiled artifacts.

It remains independent of content authoring, routing, compilation, and storage.

Presentation is generated through documented rendering contracts rather than direct access to authored content.

---

# What is the HTML Renderer?

The HTML Renderer is a Renderer implementation that generates HTML Rendered Artifacts.

It consumes immutable compiled artifacts and runtime information supplied by the Rendering Engine.

---

# Responsibilities

The HTML Renderer is responsible for:

- Rendering semantic HTML
- Resolving presentation templates
- Integrating Rendering Assets
- Producing HTML output
- Producing Rendering Diagnostics

The HTML Renderer shall not perform:

- Content Compilation
- Design Compilation
- Route Resolution
- Localization
- Database queries
- Asset discovery

---

# Inputs

The HTML Renderer consumes:

- Compiled Page
- Compiled Design
- Rendering Context

All inputs are assumed to be valid.

---

# Rendering Process

The conceptual rendering process is:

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
       Template Resolution
               │
               ▼
      Component Rendering
               │
               ▼
        HTML Document
```

---

# Template Resolution

The HTML Renderer resolves presentation templates appropriate for each Component Instance.

Template selection is implementation-defined but shall remain deterministic.

Component Definitions do not render themselves.

---

# Component Rendering

Each resolved Component Instance is rendered into semantic HTML.

Component rendering shall preserve the structural hierarchy defined by the Compiled Page.

Rendering shall not modify compiled artifacts.

---

# Asset Integration

The HTML Renderer consumes the resolved Asset Manifest supplied through the Rendering Context.

Typical integrations include:

- Stylesheets
- JavaScript
- Fonts
- Icons
- Runtime metadata

The HTML Renderer performs no asset discovery.

---

# Progressive Enhancement

Generated HTML shall remain functional without client-side JavaScript.

Optional enhancements may be provided through:

- Vanilla JavaScript
- HTMX
- Other client-side technologies

Client-side behavior enhances, but does not replace, server-generated HTML.

---

# Accessibility

The HTML Renderer should preserve accessibility information supplied by compiled artifacts.

Examples include:

- Alternative text
- Semantic landmarks
- ARIA attributes
- Captions
- Structured metadata

Accessibility should not depend upon client-side enhancements.

---

# Diagnostics

The HTML Renderer may produce Rendering Diagnostics.

Examples include:

- Template compatibility issues
- Missing presentation resources
- Rendering warnings
- Informational notices

Diagnostics remain separate from the HTML output.

---

# Determinism

Given identical:

- Compiled Page
- Compiled Design
- Rendering Context

the HTML Renderer shall always produce identical HTML output.

---

# Relationship to the Rendering Engine

The Rendering Engine selects and executes the HTML Renderer.

The HTML Renderer remains independent of renderer selection logic.

---

# Relationship to Component Architecture

The HTML Renderer renders resolved Component Instances according to their presentation templates.

Component Definitions remain independent of HTML generation.

---

# Relationship to Asset Management

The HTML Renderer consumes the resolved Asset Manifest.

Asset resolution is completed before rendering begins.

---

# Relationship to Django

The framework's reference implementation may use Django Templates as its presentation technology.

Alternative template engines may be introduced without changing the architectural contracts defined by this document.

---

# Extensibility

Applications may extend the HTML Renderer through documented renderer extension points.

Extensions shall preserve deterministic rendering, progressive enhancement, and renderer independence.

---

# Summary

The HTML Renderer is the reference implementation of the django-mcms Rendering Architecture.

By transforming immutable compiled artifacts into semantic HTML while remaining independent of content authoring, routing, compilation, and storage, the HTML Renderer demonstrates the framework's renderer-independent design and provides a robust foundation for server-side rendering, progressive enhancement, and future presentation technologies.
