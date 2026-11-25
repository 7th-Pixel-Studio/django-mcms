# Glossary

**Project:** django-mcms

**Documentation Version:** 0.1.0

**Status:** Accepted

**Applies To:** Entire Project

**Author:** 7th Pixel Studio

---

# Purpose

This document defines the terminology used throughout the django-mcms documentation.

The glossary establishes a common vocabulary for contributors, users, and maintainers. Unless explicitly stated otherwise, terms used throughout the project documentation shall have the meanings defined in this document.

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

- mcms-core
- mcms-render
- mcms-design
- mcms-pages

Each package has a clearly defined responsibility and public API.

---

## Module

A Python module within a package.

Modules are implementation details and should not be confused with Packages.

---

# Rendering

## Renderer

A renderer is a component of the rendering subsystem responsible for producing a specific output representation from a RenderTree.

Renderers are independent of any output format.

Examples include:

- HTML Renderer
- PDF Renderer
- Email Renderer
- Static Site Renderer

---

## RenderTree

A structural representation composed of RenderNodes and their relationships, managed by `mcms_render`.

A RenderTree represents the composition of component instances and provides the structural foundation for tree manipulation, composition and rendering.

RenderTrees are used by page content, layouts and templates.

---

## Rendering Pipeline

The sequence of operations performed by the rendering subsystem to prepare and render a RenderTree into the required output representation.

The rendering pipeline operates on the resolved structural representation and separates tree composition from output rendering.

---

# Components

## Component

A reusable element of the MCMS component system that defines the properties, capabilities, structure and behaviour of a particular component type.

Components are represented by component instances within RenderTrees.

Component definitions do not own RenderTree relationships, data retrieval or the rendering pipeline.

Component presentation is managed through the MCMS design system, and data binding is resolved through the data architecture.

---

## Component Definition

The definition of a component type, including its properties, capabilities, structural characteristics and supported behaviour.

---

## Component Instance

A specific instance of a Component Definition represented within a RenderTree.

A Component Instance contains the values and configuration associated with that occurrence of the component.

---

## Component Registry

A registry used to register component definitions under named identifiers.

The Component Registry follows the `mcms_core.Registry` registration contract.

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

# Design System

## Design System

The subsystem responsible for defining, resolving and compiling the visual styling of MCMS components through design tokens, styles, themes, responsive rules, interactive states and other supported design constructs.

The design system compiles its resolved design representation to CSS.

---

## Design Document

A structured document that implements a Design Specification.

A Design Document defines the complete visual identity of an application by declaring Design Tokens, inheritance relationships, effects, responsive behaviour, component overrides, assets, and other design configuration.

A Design Document is validated against the Design Specification before being compiled into a Compiled Design.

Design Documents are renderer-independent and may be serialized as JSON, YAML, TOML, database records, or other supported formats.

Applications may provide one or more Design Documents.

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

Style information associated with a component or component instance, resolved according to the style composition rules defined by the MCMS design system.

---

# Content

## Page

A page is a page-level resource within MCMS that maintains its page-specific content RenderTree and references a layout used to compose the page for rendering.

A page also contains the metadata and other information required for its management and routing.

---

## Layout

A reusable structural definition represented by a RenderTree that establishes the shared structure used by pages.

A layout contains MCMS components and identifies the page content injection point through a designated Empty component instance.

Layout composition is performed by `mcms_render` when a layout is combined with page content.

---

# Registry

## Registry

A registration mechanism that associates named identifiers with registered objects.

The generic MCMS Registry supports the `register(name, item)` operation and does not inherently provide discovery, lookup, enumeration or lifecycle management.

---

## Registration

The process of associating a named object with a Registry through its registration mechanism.

---

## Plugin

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

A visual effect that changes the appearance or state of an element over time.

Animation definitions are supported by the MCMS design system and are compiled into CSS as part of the design compilation process.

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

Breaking changes require a new major version.

---

## Internal API

An implementation detail not intended for external use.

Internal APIs may change without notice.

---

# Plugin

An installable declarative package for MCMS containing a manifest and supported resources such as JSON RenderTree templates, frontend assets and editor assets.

The initial MCMS plugin architecture does not execute plugin Python code or provide arbitrary HTML or Django template resources.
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

The Glossary may be updated as MCMS evolves.

Terms should be added when they represent established architectural concepts, domain terminology or vocabulary used consistently across the project documentation.

The Glossary should not introduce architectural decisions or abstractions that have not been established by the relevant ADRs.

---

# Summary

The Glossary establishes the official terminology used throughout django-mcms.

All architecture documents, RFCs, API references, guides, and implementation discussions should use these definitions consistently to ensure clarity and maintainability across the project.
