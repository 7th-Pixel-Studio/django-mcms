# django-mcms Documentation

**Project:** django-mcms

**Documentation Version:** 0.1.0

**Status:** Draft

**Applies To:** Entire Project

**Author:** 7th Pixel Studio

---

# Purpose

This directory contains the official documentation for **django-mcms**, an open, modular Content Management System (CMS) framework built with Django.

The documentation is the authoritative source describing the architecture, design decisions, public APIs, coding standards, and development processes of the framework.

The project follows a **documentation-first** philosophy. Features are designed and documented before they are implemented. The source code is expected to conform to the documented specifications.

---

# Scope

The documentation covers:

- Project vision and long-term objectives
- Architectural specifications
- Design decisions and RFCs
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

The **Architecture** directory defines the structure of the framework.

These documents describe the current architecture and are considered the primary technical reference for the project.

Examples include:

- Project vision
- Design principles
- Package architecture
- Rendering pipeline
- Component system
- Design System
- Registry architecture
- Testing strategy
- Coding standards
- Versioning policy

Architecture documents describe **how the framework is designed to work**.

---

## RFC (Request for Comments)

RFCs document significant architectural proposals and design decisions.

Each RFC records:

- The motivation behind a proposal
- Alternative solutions that were considered
- The chosen approach
- The expected impact on the project

RFCs provide historical context for architectural decisions and remain in the repository permanently.

Not every RFC becomes part of the framework.

Only accepted RFCs become authoritative.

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

# Documentation Hierarchy

Not all documentation has the same authority.

The following precedence applies.

| Priority | Documentation     | Purpose                                        |
| -------- | ----------------- | ---------------------------------------------- |
| 1        | Architecture      | Defines how the framework is designed          |
| 2        | Accepted RFCs     | Explains why architectural decisions were made |
| 3        | API Documentation | Defines the supported public interfaces        |
| 4        | Guides            | Explains how to use the framework              |
| 5        | Assets            | Supporting material                            |

If two documents appear to conflict, the document with the higher precedence shall be considered authoritative.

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
