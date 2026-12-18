# Vision

**Project:** django-mcms

**Documentation Version:** 0.1.0

**Status:** Accepted

**Applies To:** Entire Project

**Author:** 7th Pixel Studio

---

# Purpose

This document defines the long-term vision for **django-mcms**.

It describes the purpose of the project, its intended audience, the problems it aims to solve, and the guiding objectives that shape its evolution.

This document is normative and serves as the highest-level architectural reference for the framework.

---

# Scope

The Vision defines the strategic direction of django-mcms.

It does not describe implementation details, package responsibilities, or technical specifications. Those concerns are addressed in subsequent architecture documents.

---

# Vision Statement

**django-mcms shall be a modular, extensible, and renderer-independent content management framework that represents content as structured data rather than presentation.**

The framework shall provide a robust foundation for building websites, applications, and publishing systems while remaining independent of any specific editing experience or rendering technology.

The framework shall encourage clean architecture, composability, and long-term maintainability through clearly defined package boundaries and stable public interfaces.

---

# Mission

The mission of django-mcms is to provide developers with a framework that:

- Represents content as structured, portable data.
- Separates content, presentation, editing, and rendering into independent concerns.
- Enables multiple rendering targets from a common content model.
- Encourages modular development through separate sub-packages that a project enables individually.
- Provides a consistent developer experience through comprehensive documentation, testing, and stable public APIs.

---

# Target Audience

django-mcms is intended for:

## Framework Developers

Developers extending or contributing to the framework itself.

---

## Package Developers

Developers building reusable packages, components, effects, registries, and integrations.

---

## Application Developers

Developers building websites or applications using django-mcms.

---

## Organizations

Teams requiring a maintainable, extensible CMS platform capable of evolving alongside their products.

---

# Core Objectives

django-mcms shall strive to achieve the following objectives.

## Modularity

Every major capability shall exist as a separate sub-package (and Django app) wherever practical.

Applications should enable only the functionality they require.

---

## Extensibility

The framework shall encourage extension through documented public APIs and registries rather than modification of framework internals.

---

## Renderer Independence

The framework shall not depend upon any specific rendering technology.

HTML, PDF, email, static site generation, search indexing, and future rendering targets should be achievable through dedicated renderers.

---

## Structured Content

Content shall be represented as structured data.

Presentation shall be derived from structured content rather than embedded within it.

---

## Design Independence

Visual appearance shall be defined through the Design System.

Components shall consume Design System tokens rather than hard-coded styling values.

---

## Progressive Enhancement

Generated content should remain functional without client-side JavaScript wherever practical.

JavaScript shall enhance behaviour rather than provide core functionality.

---

## Developer Experience

The framework shall prioritize:

- Clear APIs
- Predictable structure
- Excellent documentation
- Comprehensive automated testing
- Strong typing
- Consistent conventions

---

# Architectural Direction

django-mcms shall separate responsibilities into independent architectural layers.

These layers include, but are not limited to:

- Content
- Rendering
- Design System
- Components
- Registries
- Public APIs

Each layer shall have clearly defined responsibilities and well-documented extension points.

---

# Open Framework

The django-mcms framework shall be developed as an open-source project.

The framework shall expose documented extension points that allow third parties to build tooling, integrations, components, and editors.

The framework shall remain fully functional without requiring any specific commercial tooling.

---

# Editing Experience

The framework shall remain independent of any particular content editing interface.

Visual editors, command-line tools, automated workflows, and future editing experiences shall communicate with the framework exclusively through documented public interfaces.

The official visual editor (`mcms.editor`) ships with the framework, but is a client of it: it changes content only through the same operations, validation and permissions that any other client would use, and nothing below it depends on it.

---

# Documentation

Documentation shall be considered a first-class project artifact.

New functionality should be documented before implementation begins.

Documentation shall evolve alongside the framework.

Outdated documentation shall be treated as a defect.

---

# Testing

Every public feature shall have automated tests.

Testing shall verify both correctness and compatibility with documented behaviour.

Testing is considered an essential part of implementation rather than an optional activity.

---

# Long-Term Goals

The long-term goals of django-mcms include:

- A mature package ecosystem.
- Multiple rendering targets.
- A stable public API.
- Comprehensive Design System support.
- Community-developed extensions.
- Multiple demonstration applications.
- A complete documentation website.
- Long-term backwards compatibility through semantic versioning.

---

# Non-Goals

django-mcms does not aim to:

- Be a traditional template-based CMS.
- Require a specific frontend framework.
- Require a specific visual editor.
- Couple rendering to HTML.
- Couple content to presentation.
- Encourage modification of framework internals.
- Replace Django itself.

---

# Success Criteria

The project shall be considered successful if it enables developers to:

- Build maintainable CMS-driven applications.
- Extend the framework without modifying its source.
- Render the same structured content through multiple rendering targets.
- Create reusable packages and components.
- Adopt only the packages required for their applications.
- Understand the framework through its documentation without requiring knowledge of internal implementation details.

---

# Future Evolution

The Vision is expected to remain stable throughout the lifetime of the project.

Changes to the Vision represent significant architectural shifts and shall require an accepted Architecture Decision Record (ADR) before implementation.

---

# Summary

django-mcms is a modular content management framework built on the principle that content, presentation, rendering, and editing are independent concerns.

The framework is designed to be renderer-independent, package-oriented, extensible, documentation-first, and driven by structured content.

Every architectural decision should support this vision and contribute to a framework that remains maintainable, extensible, and approachable for developers while enabling organizations such as 7th Pixel Studio to build differentiated tooling on top of a stable and open foundation.
