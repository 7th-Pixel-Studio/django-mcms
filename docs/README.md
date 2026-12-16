# django-mcms Documentation

**Project:** django-mcms

**Documentation Version:** 0.1.0

**Status:** Accepted

**Applies To:** Entire Project

**Author:** 7th Pixel Studio

---

# Purpose

This directory contains the official documentation for **django-mcms**, an open, modular Content Management System (CMS) framework built with Django.

The documentation provides the project's vision, guiding principles, repository and package structure, architectural decisions, public APIs, development standards and guides.

The project follows a documentation-first approach to architectural decisions. Architectural decisions are recorded in Architecture Decision Records (ADRs), while the implementation is expected to conform to the accepted architectural decisions and applicable specifications.

---

# Scope

The documentation covers:

- Project vision and long-term objectives
- Architectural specifications
- Architecture Decision Records (ADRs)
- Public APIs
- Development standards
- Testing requirements
- Package architecture
- User and developer guides
- Examples and tutorials

Implementation details that are not part of the public contract may evolve over time, provided they continue to satisfy the documented specifications.

---

# Documentation Structure

The documentation is organized into the following sections.

## Architecture

The Architecture directory contains the foundational architecture documents and Architecture Decision Records (ADRs) for django-mcms.

### Architecture Overview

The following documents provide a high-level overview of the framework:

- **Vision** — Defines the goals and long-term direction of django-mcms.
- **Principles** — Establishes the guiding principles for framework development and architectural decisions.
- **Repository Structure** — Describes how the repository is organised.
- **Package Architecture** — Provides an overview of framework packages and their responsibilities.

These documents provide context and orientation. They do not replace or independently redefine architectural decisions recorded in ADRs.

### Architecture Decision Records

ADRs record specific architectural decisions, including their context, rationale, consequences and alternatives considered.

ADRs are the authoritative reference for architectural decisions.

Accepted ADRs define the established architectural direction. Proposed, rejected, superseded or deprecated ADRs must be interpreted according to their documented status.

When an architectural decision changes, the relevant ADRs should be updated or superseded rather than relying on separate descriptive architecture documents to redefine the decision.

---

## Packages

The Packages directory has one page per sub-package of `mcms` (for example
`Packages/render.md` for `mcms.render`), describing what it is responsible for.

For how to set up a development environment, run the checks, and see what is
being worked on, read `DEVELOPMENT.md` at the repository root.

---

## API

The API documentation defines the public interfaces exposed by django-mcms.

This includes:

- Python APIs
- Extension points
- Registries
- Public classes
- Public functions
- Public protocols

The API documentation represents the supported public contract of the framework.

Breaking changes to documented APIs require a major version increase in accordance with the project's versioning policy.

---

## Guides

Guides are instructional documents intended for framework users and contributors.

Typical guides include:

- Installation
- Creating Components
- Creating Packages
- Working with the Design System
- Rendering Pages
- Extending Registries
- Testing Packages

Guides explain **how to accomplish a task** rather than how the framework is internally designed.

---

## Assets

The Assets directory contains diagrams, illustrations, and other supporting documentation resources referenced by the documentation.

These files are not normative but exist to improve understanding.

---
# Documentation Authority

Different documentation serves different purposes within django-mcms.

## Architectural Decisions

Architecture Decision Records (ADRs) are the authoritative source for specific architectural decisions.

An accepted ADR establishes the decision it records. Proposed ADRs represent decisions that have not yet been finalized. Superseded and deprecated ADRs must be interpreted according to their documented status.

## Architecture Overview Documents

Vision, Principles, Repository Structure and Package Architecture provide context and orientation.

These documents should remain consistent with accepted ADRs and must not independently redefine architectural decisions.

## API Documentation

API documentation defines the supported public interfaces of the framework.

It must remain consistent with the architecture and actual implementation.

## Guides

Guides explain how to use, configure or develop with the framework.

They must remain consistent with the supported APIs and established architectural decisions.

## Supporting Assets

Diagrams, illustrations and other assets support the documentation but do not independently establish architectural decisions.

If documentation conflicts with an accepted ADR, the ADR takes precedence for the architectural decision it establishes.

If documentation conflicts with the actual public API or implementation, the discrepancy should be reviewed and corrected rather than assumed to be intentional.

---

# Documentation Principles

All project documentation shall adhere to the following principles.

## Documentation First

New functionality should be documented before implementation begins.

---

## Accuracy

Documentation should accurately describe the behaviour of the framework.

Outdated documentation is considered a defect.

---

## Consistency

Documentation should use consistent terminology, formatting, and structure throughout the project.

---

## Clarity

Documentation should be written in precise, objective language.

Ambiguous wording should be avoided.

---

## Maintainability

Documentation should be organized into focused documents with clearly defined responsibilities.

Large monolithic documents should be avoided whenever practical.

---

# Versioning

Architecture documents evolve alongside the framework.

Each document shall include:

- Documentation Version
- Status
- Applicable Packages
- Author

Major architectural changes should be accompanied by an RFC.

---

# Contributing to the Documentation

Documentation contributions should follow the same review process as source code.

A documentation change is expected whenever:

- A new public feature is introduced.
- A public API changes.
- A new architectural decision is adopted.
- Existing behaviour changes.
- A package is added or removed.

Documentation and implementation should remain synchronized.

---

# Future Documentation

As django-mcms evolves, additional documentation categories may be introduced where appropriate.

Examples include:

- Deployment
- Security
- Performance
- Internationalization
- Accessibility
- Migration Guides
- Release Notes

These additions shall preserve the existing documentation hierarchy.

---

# Summary

The documentation is the primary source of truth for django-mcms.

Architecture defines the framework.

RFCs explain architectural decisions.

API documentation defines the public contract.

Guides assist users and contributors.

The implementation exists to satisfy the documented specification.
