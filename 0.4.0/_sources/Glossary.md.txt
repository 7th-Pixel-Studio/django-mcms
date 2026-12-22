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

A sub-package of `mcms` (for example `mcms.render`). Each is a separate Django app; all ship in the one `django-mcms` distribution (ADR-016).

Examples include:

- mcms.core
- mcms.render
- mcms.design
- mcms.pages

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

A structural representation composed of RenderNodes and their relationships, managed by `mcms.render`.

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

The definition of a component type, including its properties, capabilities, structural characteristics and supported behaviour. In the code: `Component` (`mcms.components.component`).

---

## Component Instance

A specific instance of a Component Definition represented within a RenderTree.

A Component Instance contains the values and configuration associated with that occurrence of the component. In the code: `RenderNode` (`mcms.render.node`); editors call it an *element*.

---

## Component Registry

A registry used to register component definitions under named identifiers.

The Component Registry follows the `mcms.core.registry.Registry` contract.

---

# Events

## Event

A structured message about something that happened during an operation
(rendering a page, an editor request): its severity, a code such as
`render.node_failed`, a message, and the node or field concerned. Events
describe the operation; they never change its output. Earlier documents
call them *diagnostics*. In the code: `MCMSEvent` (`mcms.core.events`).

---

## Error id

The unique id of an event. The editor, the error page and the server log
all show it, so a problem a person reports can be found in the log.

---

# Design System

## Design System

The subsystem responsible for defining, resolving and compiling the visual styling of MCMS components through design tokens, styles, themes, responsive rules, interactive states and other supported design constructs.

The design system compiles its resolved design representation to CSS.

---

## Design Document

A structured document that implements a Design Specification.

In MCMS, a design document is a **theme** (theme JSON, ADR-008). A Design Document defines the complete visual identity of an application by declaring Design Tokens, inheritance relationships, effects, responsive behaviour, component overrides, assets, and other design configuration.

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

A layout contains MCMS components and marks the place for page content with its **content node**: a `primary` or `empty` node whose `layout-content` value is true (the **Layout Data Content** template). Every layout must have one.

Layout composition is performed by `mcms.layouts` (`LayoutManager.join_layout_to_content`), which places the page's tree inside the content node.

---

# Registry

## Registry

A registration mechanism that associates named identifiers with registered objects.

The generic MCMS Registry (`mcms.core.registry.Registry`) supports `register(name, item)`, `get(name)`, `unregister(name)` and enumeration of its names and items. It does not discover items by itself: apps register them in `AppConfig.ready()`.

---

## Registration

The process of associating a named object with a Registry through its registration mechanism.

---

## Extension point

A documented place where a project adds to MCMS without changing its code:
a registry (components, data sources, field types, templates, form
handlers), the `mcms/page.html` template, or a plugin. See the
[API reference](API/README.md).

---

# Effects

## Effect

A reusable visual or behavioural enhancement that may be applied to Components.

An effect is a named style in a theme (properties, states, responsive
rules), compiled to the class `effect-<name>`. Elements switch effects on in
their style; theme styles list them and get them merged in. Effects are
independent of Component implementations (since 0.2.0).

---

## Animation

A visual effect that changes the appearance or state of an element over time.

Animation definitions are keyframes in the theme, compiled to `@keyframes`. Elements choose one, with a trigger (in view, on load, repeating), a duration and a delay; the bundled `mcms_motion` plugin starts in-view animations (since 0.2.0).

---

## Shared section

A part of a page edited once and placed on many pages and layouts of a site, by its identifier. It has a draft and a published version; pages show the published one, so publishing it changes every page at once. Unlike a template, it is not copied into the page (since 0.3.0).

---

## Menu

A list of links of a site, to its pages or to addresses, up to three levels deep, edited in the admin and shown by a Menu element with the current page marked. Page links follow their page's path and title (since 0.3.0).

---

## Plugin hook

The optional `plugin` and `plugin_options` fields every element has, rendered as `data-mcms-plugin` and `data-mcms-plugin-options`. A plugin's templates set them so its script can find its elements and read their options (since 0.3.0).

---

## Plugin requirement

`requires_mcms` in `plugin.json` (and in store releases): the MCMS versions a plugin works with, such as `>=0.3.0`. Sites that do not meet it refuse the plugin, saying why, and the store offers them the newest release they meet (since 0.3.0).

---

## Plugin setting

A value a plugin lets a superuser set per site (a message, a colour, an ID), declared in `plugin.json` as an MCMS content field with a default. Settings are public: they reach templates (`--plugin.<plugin>.<setting>--`), scripts and CSS on every page (since 0.3.0).

---

## Theme package

A folder (usually a repository of its own) holding a theme, its starter's layouts, shared sections and pages, templates for the editor, the plugins it needs, photo credits and a `manifest.json`: what the theme store lists and installs (since 0.4.0).

---

## Starter

A theme's layouts, shared sections and sample pages, loaded into a site from **Store themes › Load starter**. It adds and never overwrites: taken names and addresses get new ones (since 0.4.0).

---

## Rendition

A smaller copy of a library image, in WebP, made when the image is uploaded (with Pillow installed). Pages list an image's renditions in `srcset` and the browser downloads the smallest one that is sharp on its screen. The original is never changed.

---

## Focal point

The most important part of an image, chosen by clicking it in the file library. When a page crops the image to another shape, the focal point stays in view.

---

## Folder (files)

A path such as `blog/2026` that organises the file library. Stored on each file; a folder exists while a file is in it. Moving a file between folders does not change its URL.

---

## Extra

An optional part of the `django-mcms` distribution, installed by name: `pip install "django-mcms[images]"`. Each extra adds libraries for one feature; `all` installs every extra. Without an extra, its feature falls back to simpler behaviour.

---

# Editor

## Editor

Software used to create and modify Pages.

The official visual editor (`mcms.editor`) ships with MCMS but is a client of it: it changes content only through the same operations, validation and permissions as any other client.

Nothing in MCMS below the editor depends on it.

---

## Preview

A rendered representation of content generated for editing purposes.

Preview rendering shall use the same rendering pipeline as production rendering wherever practical.

---

# Public API

## Public API

Any interface documented in the [API reference](API/README.md) for use by projects.

From version 1.0, breaking changes require a new major version; before 1.0, a minor version may change it, recorded in `CHANGELOG.md`.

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

The uv workspace of the django-mcms repository.

The workspace has two members: the `django-mcms` distribution and the `mcms-demo` application.

---

# Monorepo

The Git repository containing the django-mcms distribution, its tests, documentation, the demo application and development tooling.

---

# Future Terms

The Glossary may be updated as MCMS evolves.

Terms should be added when they represent established architectural concepts, domain terminology or vocabulary used consistently across the project documentation.

The Glossary should not introduce architectural decisions or abstractions that have not been established by the relevant ADRs.

---

# Summary

The Glossary establishes the official terminology used throughout django-mcms.

All architecture documents, ADRs, API references, guides, and implementation discussions should use these definitions consistently to ensure clarity and maintainability across the project.
