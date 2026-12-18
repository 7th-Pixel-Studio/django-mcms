# ADR-009: Recursive Component Tree and Layout Composition Architecture

- **Status:** Accepted; see "Implementation notes" at the end
- **Date:** 2026-08-05
- **Decision Owners:** 7th Pixel Studio
- **Scope:** `mcms.components`, `mcms.layouts`, `mcms.pages`, `mcms.render`
- **Related Components:** `ComponentDefinition`, `ComponentInstance`, `RenderNode`, `RenderTree`, `LayoutDefinition`, `Empty`, `Resolver`, `Renderer`

---

## Context

MCMS is designed as a modular, runtime-configurable CMS where every visible element can be composed, styled, reused and customized.

The initial architecture proposed three independent concepts:

- Components
- Layouts
- Pages

During the initial architectural design, it became apparent that layouts and components both described visual composition. Maintaining both abstractions introduced unnecessary duplication of concepts such as:

- Composition
- Rendering
- Runtime editing

The initial decision was therefore to remove `mcms.layouts` and represent all visual structures through component composition.

However, further architectural development introduced a distinction between two different forms of reuse:

1. **Component and template reuse:** Reusing individual components or predefined component compositions within page content.
2. **Page layout reuse:** Reusing a structural page shell across multiple pages while allowing each page to provide its own content.

A website commonly shares structural elements across pages, such as:

- Headers
- Navigation
- Sidebars
- Footers
- Main content containers

Although these structures can be represented using components, treating an entire reusable page structure as ordinary page content does not adequately express the relationship between a shared layout and the content belonging to an individual page.

MCMS therefore requires a dedicated layout abstraction that can:

- Represent reusable page structures.
- Be defined independently of individual pages.
- Contain ordinary MCMS components.
- Identify where page-specific content should be injected.
- Be composed with page content without modifying either original definition.

The existing RenderTree architecture already provides the common structural representation required to achieve this.

---

## Decision

MCMS adopts a **component tree architecture with a dedicated layout composition mechanism**.

Components remain the fundamental building blocks of all visual structures.

Layouts are reintroduced as a separate architectural concept, but they do not introduce another component model or rendering representation.

Instead, a layout is a reusable definition built around a `RenderTree`.

A layout contains:

- A structural component tree.
- Ordinary MCMS components defining its structure and appearance.
- An `Empty` component instance designated as the page content injection point.

The `Empty` component uses an instance-level `layout_content` property to identify this injection point.

A page maintains its own content `RenderTree` and references a layout definition.

When a page is rendered, its content tree is composed with the layout tree to produce a single RenderTree.

The resulting tree is passed to the renderer.

### Architectural distinction

The architecture establishes three related concepts:

| Concept | Responsibility |
|---|---|
| Components | Define individual and structural visual elements. |
| Layouts | Define reusable page structures and content injection points. |
| Pages | Define page-specific content and reference the layout used to present it. |

All three ultimately use the same component and RenderTree architecture.

A layout is not a renderer, a separate component system, or an HTML template. It is a reusable structural definition represented by a RenderTree.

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

- Participate in the component tree.
- Own styles.
- Accept child components.
- Resolve into render nodes.
- Generate HTML through the rendering pipeline.

Structural components are therefore treated no differently from any other component.

### Empty Component

The `Empty` component represents an empty structural position within a component tree.

It can be used as a placeholder where content will be supplied later.

For layout composition, an `Empty` component instance can be designated as the page content injection point using:

```json
{
    "component": "empty",
    "values": {
        "layout_content": true
    }
}
```

The `layout_content` property is an instance-level designation rather than a default behaviour of the `Empty` component.

Consequently:

- An ordinary `Empty` component is not automatically a layout placeholder.
- An `Empty` component with `layout_content: true` identifies where page content is injected.
- The layout composition process uses this designation to locate the injection point.

The `Empty` component remains part of the ordinary component architecture and does not introduce a separate rendering mechanism.

---

## Layout Definitions

A layout is a reusable structural definition represented by a `RenderTree`.

It is independent of any particular page and can therefore be referenced by multiple pages.

A layout may contain any supported MCMS components, including primitive and structural components.

For example, a layout may be represented as:

```text
Layout RenderTree
│
└── Container
    │
    ├── Header
    │   └── Navigation
    │
    ├── Empty (layout_content: true)
    │
    └── Footer
```

The layout defines the shared structure, while the designated `Empty` component identifies where the page-specific content belongs.

A layout definition is responsible for describing this reusable structure. It does not contain the content of an individual page.

---

## Page Definitions

A page maintains its own content as a `RenderTree`.

A page also references the layout that should be used when presenting its content.

For example:

```text
Page
│
├── Layout Reference
│
└── Page Content RenderTree
    │
    └── Container
        │
        ├── Hero
        ├── About
        └── Contact
```

The page content tree is independent of the layout tree.

This allows multiple pages to share the same layout while maintaining completely different content structures.

For example:

```text
Main Layout
│
├── Header
├── Navigation
├── Empty (layout_content: true)
└── Footer


Home Page
│
└── Hero
    └── Featured Content


About Page
│
└── About Section
    └── Team


Contact Page
│
└── Contact Section
    └── Contact Form
```

All three pages can reference the same layout definition.

---

## Layout Composition

Layout composition is the process of combining a layout RenderTree with a page content RenderTree.

This responsibility belongs to `mcms.render` because it owns RenderTree manipulation and structural composition.

The composition process follows these steps:

1. Retrieve the layout RenderTree.
2. Clone the layout tree to create an independent composition.
3. Locate the `Empty` component instance designated with `layout_content: true`.
4. Clone the page content RenderTree.
5. Replace the designated placeholder with the cloned page content.
6. Return the resulting composed RenderTree.

The original layout and page content trees remain unchanged.

### Composition example

Before composition:

```text
Layout Tree
│
└── Container
    │
    ├── Header
    ├── Navigation
    ├── Empty (layout_content: true)
    └── Footer


Page Content Tree
│
└── Container
    │
    ├── Hero
    ├── About
    └── Contact
```

After composition:

```text
Composed RenderTree
│
└── Container
    │
    ├── Header
    ├── Navigation
    │
    ├── Container
    │   │
    │   ├── Hero
    │   ├── About
    │   └── Contact
    │
    └── Footer
```

The composed tree is a single RenderTree containing both the shared layout structure and page-specific content.

### RenderTree integrity

Composition must preserve the structural invariants of the RenderTree.

In particular:

- Every node must have a unique identifier.
- Nodes must belong to the resulting tree.
- Parent and child relationships must remain consistent.
- Node ordering must be preserved.
- The resulting tree must not contain cycles.
- Original tree instances must not be shared with the composed tree.

Cloning is therefore essential when composing layouts and page content.

---

## Runtime Component Definitions

Component definitions are declarative and are not restricted to Python source code.

Definitions may originate from:

- Built-in Python definitions
- JSON definitions
- Database-backed definitions
- Future external providers

This allows websites to customize built-in components or create entirely new reusable components without modifying application code.

Built-in and runtime-defined components are treated identically during rendering.

Layouts do not introduce another component definition mechanism. They reuse the existing component definitions and RenderTree representation.

---

## Separation of Definition and Rendering

Component definitions do not render HTML directly.

Instead, rendering is divided into distinct phases.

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
Layout Composition
        │
        ▼
Composed Render Tree
        │
        ▼
Renderer
        │
        ▼
HTML
```

The layout composition phase produces the final RenderTree consumed by the renderer.

This separation isolates declarative component definitions, layout definitions, and page definitions from runtime rendering.

---

## The Render Tree

The RenderTree is the canonical runtime representation used by MCMS.

Every renderable object is resolved into a tree of `RenderNode` objects before rendering begins.

Both layout definitions and page content use this representation.

The renderer operates exclusively on the final composed RenderTree.

It has no knowledge of:

- Component registries
- Page definitions
- Layout definitions
- Storage mechanisms
- Runtime providers

This allows rendering to remain deterministic and independent of component sources and page composition concerns.

The RenderTree remains the common representation across the entire rendering architecture.

---

## Package Responsibilities

The architecture separates responsibilities across the following packages.

### `mcms.components`

Responsible for defining the component system.

It provides:

- Component definitions.
- Primitive components.
- Structural components.
- The `Empty` component.
- Component-level behaviour and metadata.

It does not own page layouts or page composition.

### `mcms.layouts`

Responsible for reusable page layout definitions.

It provides:

- Layout definitions backed by RenderTrees.
- Layout metadata and identification.
- Access to the structural tree defining each layout.
- The designated page content injection point through the `Empty` component.

It does not introduce a separate rendering or component system.

### `mcms.pages`

Responsible for page definitions and page-specific content.

It provides:

- Page definitions.
- Page content RenderTrees.
- Layout references.
- Page-specific metadata and persistence.

It does not perform layout composition or HTML rendering.

### `mcms.render`

Responsible for RenderTree operations and rendering.

It provides:

- RenderTree construction and manipulation.
- Tree cloning and insertion.
- Layout and page content composition.
- Rendering of the final composed RenderTree.
- Rendering contexts.
- Support for future rendering backends.

The package owns composition because it owns the RenderTree and its structural invariants.

It intentionally contains no business logic specific to individual components, pages, or layout definitions.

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
Page RenderTree
        │
        │
Layout Definition
        │
        ▼
Layout RenderTree
        │
        ▼
Layout Composition
        │
        ▼
Composed RenderTree
        │
        ▼
Renderer
        │
        ▼
HTML
```

The final renderer receives one composed RenderTree.

It does not need to know whether a node originated from a layout or a page.

Future rendering backends (such as JSON, PDF, Email or native application renderers) may consume the same composed RenderTree without requiring changes to component definitions or layout definitions.

---

## Relationship with Templates

Layouts and templates serve different purposes within MCMS.

Templates provide reusable component compositions that can be inserted into page content during authoring.

Layouts provide reusable structural page shells that are composed with page content when a page is prepared for rendering.

| Concept | Purpose | Composition |
|---|---|---|
| Components | Individual and structural visual elements | Component tree |
| Templates | Reusable component compositions | Inserted into page content |
| Layouts | Reusable page structure | Composed with page content |
| Pages | Page-specific content and layout reference | Produces final composed tree |

Templates do not replace layouts, and layouts do not replace templates.

Both use the same underlying component and RenderTree architecture.

---

## Consequences

### Positive

- Components remain the fundamental building blocks of all visual structures.
- Layouts provide an explicit abstraction for reusable page structures.
- Multiple pages can share a layout without duplicating its structure.
- Page content remains independent of layout definitions.
- Layout composition reuses the existing RenderTree architecture.
- The final renderer consumes a single composed RenderTree.
- Layout composition does not require a separate rendering mechanism.
- Templates and layouts have distinct, well-defined responsibilities.
- The architecture remains extensible to future rendering backends.

### Trade-offs

- The architecture introduces a dedicated `mcms.layouts` package and its associated definition and management responsibilities.
- Layout composition introduces an additional phase before rendering.
- RenderTree cloning and insertion must preserve node identity and structural invariants.
- Layout definitions must identify where page content is injected.
- Runtime rendering requires both page and layout resolution before the final tree can be rendered.

---

## Alternatives Considered

### Removing Layouts Entirely

Rejected because reusable page structures represent a distinct concern from reusable components and authoring-time templates.

Although layouts can technically be represented as ordinary component trees, an explicit layout abstraction provides a clear relationship between shared page structure and page-specific content.

### Separate Layout and Component Rendering Systems

Rejected because layouts do not require their own component definitions or rendering representation.

Using RenderTree for both ensures that all visual structures share the same composition and rendering model.

### Components Rendering Themselves

Rejected because it tightly couples component definitions to a rendering backend and prevents the introduction of an intermediate runtime representation.

### Dedicated Layout Nodes

Rejected because layout structure is already represented by ordinary MCMS components.

The layout abstraction should identify and manage reusable structural trees rather than introduce another type of render node.

### Template-First Rendering

Rejected because templates and layouts solve different composition problems.

Templates are reusable authoring-time component compositions, whereas layouts provide shared page structure into which page content is injected.

---

## Architectural Principles

This decision establishes the following architectural principles for MCMS.

- Every visible element is represented by a component.
- Component relationships are represented in the RenderTree.
- Components are the fundamental building blocks of layouts and pages.
- Layouts are reusable structural definitions represented by RenderTrees.
- Layouts identify a page content injection point through a designated `Empty` component.
- Pages maintain their own content RenderTrees and reference layouts.
- Templates provide reusable authoring-time component compositions.
- Layout composition produces a single RenderTree before rendering.
- Layout and page content trees remain independent of the composed tree.
- RenderTree composition must preserve structural invariants and node identity.
- Component definitions are declarative.
- Rendering always occurs through a resolved RenderTree.
- The renderer consumes only RenderNodes.
- Rendering is independent of component, page, and layout definition sources.
- Runtime-defined and built-in components are treated equally.

## Implementation notes (0.1.0, 17 December 2026)

Names in the code: a component definition is `Component`
(`mcms.components.component`), a component instance is `RenderNode`
(`mcms.render.node`), a layout is `MCMSLayout` (`mcms.layouts.layout`).

Layout composition is implemented in `mcms.layouts`
(`LayoutManager.join_layout_to_content`), not in `mcms.render`, because
layouts own the knowledge of which node is the content node; `render` only
provides the tree operations it uses. The content node is a `primary` or
`empty` node whose `layout-content` value is true. The page's tree is placed
**inside** that node (the node stays, so its styling applies); neither tree
is changed, and page nodes keep their ids. See
[mcms.layouts](../../Packages/layouts.md).
