# ADR: Recursive Component Tree Rendering Architecture

- **Status:** Accepted
- **Date:** 2026-08-05
- **Decision Owners:** 7th Pixel Studio
- **Scope:** `mcms_components`, `mcms_pages`, `mcms_render`
- **Related Components:** `ComponentDefinition`, `ComponentInstance`, `RenderNode`, `RenderTree`, `Resolver`, `Renderer`

---

## Context

MCMS is designed as a modular, runtime-configurable CMS where every visible element can be composed, styled, reused and customized.

The initial architecture proposed three independent concepts:

- Components
- Layouts
- Pages

During the architectural design process, it became apparent that layouts and components both described recursive visual composition. Maintaining both abstractions introduced unnecessary duplication of concepts such as:

- nesting
- ordering
- composition
- rendering
- runtime editing

Additionally, both reusable components (such as a Hero) and page structures require the same capabilities:

- recursive composition
- runtime editing
- versioning
- styling
- rendering

This led to the conclusion that layouts should not exist as a separate architectural concept.

---

## Decision

MCMS adopts a **recursive component tree architecture**.

Every visible element in the system is represented as a component.

This includes:

- primitive components
- structural components
- composite components
- page roots

There is no separate layout abstraction.

Component composition is the single mechanism used to construct every visual structure within the CMS.

Pages reference a single root component instance which recursively composes the entire page.

---

## Component Categories

Components may represent different levels of abstraction while sharing the same composition model.

### Primitive Components

Primitive components represent individual HTML elements or simple UI elements.

Examples include:

- Text
- Image
- Button
- Link
- Icon

These components are typically leaf nodes within the component tree.

---

### Structural Components

Structural components define visual structure while remaining first-class components.

Examples include:

- Container
- Grid
- Row
- Column
- Stack
- Section

Although these components primarily influence layout, they:

- participate in the component tree
- own styles
- accept child components
- resolve into render nodes
- generate HTML

Structural components are therefore treated no differently from any other component.

---

### Composite Components

Composite components are recursively composed from other components.

Examples include:

- Header
- Hero
- Footer
- Navigation
- Card
- Gallery

Composite components define reusable UI concepts through composition rather than direct HTML generation.

---

## Recursive Composition

Every component may contain child component instances.

Composition is recursive and unlimited in depth.

For example:

```text
Hero
└── Container
    └── Grid
        ├── Image
        └── Column
            ├── Heading
            ├── Text
            └── Button
```

Pages follow exactly the same model.

```text
Page
├── Header
├── Hero
├── Features
└── Footer
```

The page is therefore simply the root of a component tree.

---

## Runtime Component Definitions

Component definitions are declarative and are not restricted to Python source code.

Definitions may originate from:

- built-in Python definitions
- JSON definitions
- database-backed definitions
- future external providers

This allows websites to customize built-in components or create entirely new reusable components without modifying application code.

Built-in and runtime-defined components are treated identically during rendering.

---

## Separation of Definition and Rendering

Component definitions do not render HTML directly.

Instead, rendering is divided into distinct phases.

```text
Component Definition
        │
        ▼
Resolver
        │
        ▼
Render Tree
        │
        ▼
Renderer
        │
        ▼
HTML
```

This separation isolates declarative component definitions from runtime execution.

---

## The Render Tree

The Render Tree is the canonical runtime representation used by MCMS.

Every renderable object is resolved into a tree of `RenderNode` objects before rendering begins.

The renderer operates exclusively on the Render Tree.

It has no knowledge of:

- component registries
- page definitions
- storage mechanisms
- runtime providers

This allows rendering to remain deterministic and independent of component sources.

---

## Rendering Pipeline

Rendering within MCMS follows the pipeline:

```text
Component Definitions
        │
        ▼
Resolver
        │
        ▼
Render Tree
        │
        ▼
Renderer
        │
        ▼
HTML
```

Future rendering backends (such as JSON, PDF, Email or native application renderers) may consume the same Render Tree without requiring changes to component definitions.

---

## Removal of Layouts

The proposed `mcms_layouts` package is removed from the architecture.

Composition is no longer represented by a dedicated layout abstraction.

Instead, composition is an intrinsic property of component definitions.

Examples include:

| Previous Concept  | New Representation   |
| ----------------- | -------------------- |
| Hero Layout       | Hero Component       |
| Two Column Layout | Two Column Component |
| Sidebar Layout    | Sidebar Component    |
| Page Layout       | Root Component Tree  |

This eliminates duplicated abstractions while simplifying the rendering model.

---

## Introduction of `mcms_render`

Rendering responsibilities are isolated within the `mcms_render` package.

The package is responsible for:

- resolving component definitions
- constructing render trees
- rendering resolved trees
- managing rendering contexts
- supporting future rendering backends

The package intentionally contains no business logic specific to individual components.

---

## Consequences

### Positive

- A single composition model exists throughout MCMS.
- Every visible element is represented consistently.
- Pages and reusable components share the same architecture.
- Runtime editing becomes uniform across pages and components.
- Rendering is backend-independent.
- Built-in and runtime-defined components are interchangeable.
- Recursive rendering becomes straightforward.
- The architecture remains highly extensible.

### Trade-offs

- Component definitions become richer than traditional template-based components.
- Runtime rendering requires an explicit resolution phase.
- Composite components become responsible for defining their own internal composition.

---

## Alternatives Considered

### Separate Layout and Component Systems

Rejected because layouts and components ultimately described the same recursive composition model, resulting in duplicated concepts and unnecessary complexity.

### Components Rendering Themselves

Rejected because it tightly couples component definitions to a rendering backend and prevents the introduction of an intermediate runtime representation.

### Dedicated Layout Nodes

Rejected because structural elements such as Container, Grid and Row ultimately participate in rendering and naturally belong within the component system.

### Template-First Rendering

Rejected because template-driven rendering limits runtime customization and prevents components from being represented independently of a rendering technology.

---

## Architectural Principles

This decision establishes the following architectural principles for MCMS.

- Every visible element is a component.
- Components compose recursively.
- Pages reference a root component.
- Component composition is the only composition mechanism.
- Component definitions are declarative.
- Rendering always occurs through a resolved Render Tree.
- The renderer consumes only Render Nodes.
- Rendering is independent of component definition sources.
- Runtime-defined and built-in components are treated equally.
