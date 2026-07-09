# Glossary

**Project:** django-mcms

**Documentation Version:** 0.1.0

**Status:** Draft

**Applies To:** Entire Project

**Author:** 7th Pixel Studio

---

# Purpose

This document defines the terminology used throughout the django-mcms documentation.

The glossary establishes a common vocabulary for contributors, users, and maintainers. Unless explicitly stated otherwise, terms used throughout the project documentation shall have the meanings defined in this document.

---

# Architectural Artifact Lifecycle

Subsystem | Rules | Definition | Instance | Compiled Artifact
Design | Design Specification | Design Document | Design Instance | Compiled Design
Components | Component Schema | Component Definition | Component Instance | Registered Component
Content | Content Schema | Content Document | — | Compiled Page

## Definitions

### Rules

The formal specification that defines what is valid within a subsystem.

### Definition

The authored, reusable description created by developers or designers that conforms to the subsystem's rules.

### Instance

A concrete application of a Definition within another subsystem. Instances contain configuration or authored values but do not redefine the Definition itself.

Not every subsystem requires an Instance concept.

### Compiled Artifact

An immutable, validated representation produced by a compilation process. Compiled artifacts are optimized for consumption by downstream systems and are independent of authoring concerns.

# General Terms

## CMS

**Content Management System (CMS)**

A software system used to create, manage, organize, and publish content.

Within django-mcms, the CMS is composed of modular packages that collectively provide content management capabilities.

---

## Framework

The collection of packages that together make up django-mcms.

The framework provides the infrastructure required to build content management systems but is not itself a complete website.

---

## Package

An independently installable Python package contained within the django-mcms monorepo.

Examples include:

- cms-core
- cms-renderer
- cms-design-system
- cms-pages

Each package has a clearly defined responsibility and public API.

---

## Module

A Python module within a package.

Modules are implementation details and should not be confused with Packages.

---

# Rendering

## Renderer

A service responsible for transforming structured content into another representation.

Renderers are independent of any output format.

Examples include:

- HTML Renderer
- PDF Renderer
- Email Renderer
- Static Site Renderer

---

## Render Tree

An intermediate representation of a page produced by the rendering pipeline.

The Render Tree represents the logical structure of a page independently of the final output format.

Output renderers consume the Render Tree rather than raw page data.

---

## Rendering Pipeline

The sequence of operations that transforms structured content into rendered output.

The rendering pipeline shall remain independent of any specific rendering technology.

---

## Asset Manifest

An Asset Manifest is a renderer-independent collection of resolved Rendering Assets required for a rendering operation.

The Asset Manifest is produced by the Asset Management subsystem and supplied through the Rendering Context.

It may include stylesheets, JavaScript, fonts, icons, runtime bundles, preload metadata, and dependency information.

The Asset Manifest is an immutable runtime artifact generated prior to renderer execution and does not contain authored content.

---

## Compiled Artifact

A Compiled Artifact is an immutable output produced by a compilation process within django-mcms.

Compiled Artifacts are deterministic, renderer-independent representations derived from authored data and intended for consumption by downstream subsystems.

Examples include Compiled Pages, Compiled Designs, and other future compiled outputs.

Compiled Artifacts are suitable candidates for caching due to their immutable nature.

---

# Components

## Component

A reusable unit responsible for presenting a specific type of content.

A Component defines:

- Structure
- Configuration Schema
- Rendering Behaviour
- Styling
- Client-side Behaviour
- Documentation
- Tests

Components do not normally contain database models or URL routing.

---

## Component Definition

The metadata describing a Component.

A Component Definition includes information required by the renderer, editor, registries, and tooling.

---

## Component Instance

A specific occurrence of a Component within a page.

Each Component Instance references a Component Definition and contains its own configuration data.

---

## Component Registry

The registry responsible for discovering and exposing available Components.

The renderer and editor query the Component Registry rather than hard-coding available Components.

---

# Diagnostics

A Diagnostic is a structured message produced by a framework process that communicates errors, warnings, or informational notices independently of the primary output of that process.

Specialized forms include:

- Compilation Diagnostics
- Rendering Diagnostics
- Future Validation Diagnostics
- Future Build Diagnostics

## Rendering Diagnostics

Rendering Diagnostics are structured messages produced during the rendering process that communicate errors, warnings, or informational notices related to renderer selection, rendering context preparation, compatibility, or renderer execution.

Rendering Diagnostics are generated independently of the Rendered Artifact and are intended for developers, tooling, editors, automated tests, and other systems that consume rendering results.

Rendering Diagnostics do not form part of the rendered output and shall not alter the Rendered Artifact.

Successful rendering may produce informational diagnostics, while rendering failures produce one or more error diagnostics that prevent the successful generation of a Rendered Artifact.

Rendering Diagnostics are not Rendered Artifacts. They describe the rendering process rather than its successful output.

---

## Compilation Diagnostics

Compilation Diagnostics are structured messages produced during the compilation process that describe the outcome of validation, resolution, and compatibility analysis.

Diagnostics communicate errors, warnings, and informational notices without forming part of a compiled artifact.

A successful compilation may produce informational diagnostics, while a failed compilation produces one or more error diagnostics that prevent the generation of a compiled artifact.

Diagnostics are intended for developers, tooling, editors, automated tests, and other systems that consume compilation results.

Diagnostics are immutable outputs of the compilation process.

Compilation Diagnostics are not Compiled Artifacts. They describe the compilation process rather than its successful output.

---

# Compilation System

## Hierarchical Override

A Hierarchical Override is an architectural pattern in which a derived artifact selectively replaces portions of a base artifact while inheriting all unchanged values.

Hierarchical Overrides reduce duplication by allowing only the differences between related artifacts to be explicitly defined.

Override resolution is deterministic and preserves the logical identity of the underlying artifact.

Hierarchical Overrides may be applied within multiple subsystems of django-mcms, including the Design System, Localization, Component Overrides, and other future extensibility mechanisms.

Override resolution occurs before compilation completes, ensuring that compiled artifacts contain fully resolved values.

---

# Design System

## Design System

The collection of design tokens and visual rules that define the appearance and behaviour of a website.

The Design System is represented as structured data and may be exported or imported as JSON.

---

## Design Specification

The formal definition of the Design System language.

A Design Specification defines the structure, rules, constraints, and semantics that all Design Instances must follow.

The Design Specification is maintained by the framework and serves as the contract for validation, compilation, and future compatibility.

Applications consume a Design Specification but do not modify it.

---

## Design Document

A structured document that implements a Design Specification.

A Design Document defines the complete visual identity of an application by declaring Design Tokens, inheritance relationships, effects, responsive behaviour, component overrides, assets, and other design configuration.

A Design Document is validated against the Design Specification before being compiled into a Compiled Design.

Design Documents are renderer-independent and may be serialized as JSON, YAML, TOML, database records, or other supported formats.

Applications may provide one or more Design Documents.

---

## Compiled Design

A renderer-neutral representation produced by compiling a validated Design Document according to a Design Specification..

A Compiled Design contains fully resolved design information after validation, inheritance, token resolution, and override processing have completed.

Compiled Designs are immutable and may be cached or reused across multiple rendering operations.

Renderers consume a Compiled Design rather than a Design Instance.

The internal representation of a Compiled Design is an implementation detail of the Design System and shall not be relied upon by external packages.

---

## Design Token

A reusable design value defined by the Design System.

Examples include:

- Colours
- Typography
- Spacing
- Radius
- Shadows
- Animation Durations

Components consume Design Tokens instead of hard-coded values.

---

## Component Style

Styling information specific to a Component Instance.

Component Styles override Component defaults without modifying the Design System itself.

---

# Content

## Page

A structured collection of Component Instances representing a single piece of rendered content.

Pages are represented as structured data rather than handwritten templates.

---

## Layout

The hierarchical arrangement of Components within a Page.

Layouts define structure rather than visual appearance.

---

## Content Tree

The hierarchical representation of all Components contained within a Page.

The Content Tree is the input to the rendering pipeline.

---

# Registry

## Registry

A service responsible for discovering and exposing framework extensions.

Registries remove the need for hard-coded references between packages.

---

## Registration

The process by which an extension becomes available through a Registry.

---

## Extension

Any object that extends the capabilities of the framework without modifying existing framework code.

Examples include:

- Components
- Renderers
- Effects
- Validators

---

# Effects

## Effect

A reusable visual or behavioural enhancement that may be applied to Components.

Effects may consist of:

- CSS
- JavaScript
- Renderer Metadata

Effects are independent of Component implementations.

---

## Animation

A specific type of Effect responsible for changing the visual appearance of an element over time.

Animations are defined by the Design System and consumed by Components.

---

# Editor

## Editor

Software used to create and modify Pages.

The official visual editor developed by 7th Pixel Studio is considered an external client of the framework.

The framework shall not depend upon any specific editor implementation.

---

## Preview

A rendered representation of content generated for editing purposes.

Preview rendering shall use the same rendering pipeline as production rendering wherever practical.

---

# Public API

## Public API

Any interface explicitly documented for use by framework consumers.

Public APIs shall follow the project's versioning policy.

Breaking changes require a new major version.

---

## Internal API

An implementation detail not intended for external use.

Internal APIs may change without notice.

---

# Plugin

A Package or Extension that adds functionality to the framework through documented extension points.

Plugins shall communicate with the framework through public APIs.

---

# Workspace

The collection of Packages developed together within the django-mcms monorepo.

The Workspace exists for development convenience and does not affect package independence.

---

# Monorepo

The Git repository containing all official django-mcms Packages, documentation, demonstrations, and development tooling.

Packages remain independently installable despite sharing a common repository.

---

# Future Terms

Additional terminology may be introduced as the framework evolves.

New architectural concepts should be added to this glossary before being referenced elsewhere in the documentation.

---

# Summary

The Glossary establishes the official terminology used throughout django-mcms.

All architecture documents, RFCs, API references, guides, and implementation discussions should use these definitions consistently to ensure clarity and maintainability across the project.
