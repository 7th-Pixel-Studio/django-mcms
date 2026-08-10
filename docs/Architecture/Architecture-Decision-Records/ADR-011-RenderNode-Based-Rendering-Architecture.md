# ADR: RenderNode-Based Rendering Architecture

- **Status:** Accepted
- **Date:** 2026-08-10
- **Decision Owners:** 7th Pixel Studio
- **Scope:** `mcms_render`
- **Related Components:** `RenderNode`, `RenderTree`, `Renderer`, `Component`, `ComponentRegistry`, `mcms_components`, `mcms_design`

---

## Context

`django-mcms` requires a rendering architecture capable of representing pages and reusable compositions as editable trees of components.

The `mcms_components` package defines the reusable building blocks that MCMS can render. Components define their HTML representation, fields, attributes, metadata and other rendering capabilities. However, a component definition does not represent a particular instance of that component on a page.

For example, the `Button` component definition describes what a button is:

```text
Button
├── html_tag = "button"
├── fields
├── attributes
└── metadata
```

A page, however, may contain many individual button instances:

```text
Page
├── Button
├── Button
└── Button
```

Each instance may have different values, styles, positions and children.

The system therefore requires a separate runtime representation of component instances and their relationships.

The rendering system must also support:

- Recursive component composition.
- Components containing other components.
- Per-instance field values.
- Per-instance style overrides.
- Persistent identity for individual component instances.
- Runtime tree manipulation.
- Serialization and deserialization of the render tree.
- Recursive rendering into HTML.
- Future dynamic content bindings.
- Future reusable component templates.
- Future page compositions.

The architecture should provide these capabilities without introducing separate models for layouts, composite components, page layouts or other concepts that can already be represented by a recursive component tree.

---

## Decision

`django-mcms` will use a **RenderNode tree** as the fundamental representation of runtime component composition.

The `mcms_render` package will own this rendering tree and the runtime representation of component instances.

Every component instance in the tree will be represented by a `RenderNode`.

The architecture will therefore distinguish between:

```text
mcms_components
    Component definitions

mcms_render
    Component instances and their render tree
```

A simplified relationship is:

```text
Component Definition
        │
        │ instantiate
        ▼
   RenderNode
        │
        ├── values
        ├── style
        └── children
```

A complete render tree is recursively composed of RenderNodes:

```text
RenderNode
├── component
├── values
├── style
└── children
    ├── RenderNode
    ├── RenderNode
    └── RenderNode
```

---

## RenderNode

A `RenderNode` represents a single runtime instance of an MCMS component.

A RenderNode will contain, at minimum:

- A persistent UUID.
- A reference to the component it represents.
- Component field values.
- Instance-level style overrides.
- Child RenderNodes.

Conceptually:

```python
RenderNode(
    id=UUID(...),
    component="button",
    values={
        "id": "...",
        "value": "Submit",
        "type": "submit",
    },
    style=...,
    children=[],
)
```

The exact Python implementation is intentionally left to the implementation phase.

---

## Component References

A RenderNode will reference a component through its stable component identifier rather than persisting a Python `Component` object as part of the node.

For example:

```text
RenderNode
    component = "button"
```

The component registry can resolve the identifier:

```text
"button"
    ↓
ComponentRegistry
    ↓
Button Component
```

This keeps RenderNodes independent of Python object identity and allows the tree to be serialized and restored.

Component definitions remain owned by `mcms_components`.

---

## Component Values

A RenderNode stores the values supplied to its component.

The component defines the available fields:

```text
Button
├── id
├── value
├── type
└── disabled
```

The RenderNode supplies the values:

```text
Button RenderNode
├── id = "..."
├── value = "Submit"
├── type = "submit"
└── disabled = false
```

RenderNode values must be validated against the fields defined by the referenced component.

The rendering system must not duplicate field definitions from `mcms_components`.

Instead, it will use the component's field definitions as the source of truth.

---

## Instance-Level Styling

Styles belong to RenderNode instances rather than Component definitions.

The default styling for a component is provided by the MCMS Design System.

A RenderNode may provide instance-level style overrides.

The conceptual resolution flow is:

```text
Design System
      ↓
Component default styling
      ↓
RenderNode style override
      ↓
Resolved style
```

This allows two instances of the same component to have different styles without modifying the component definition.

For example:

```text
Button
├── RenderNode A
│   └── style = ...
│
└── RenderNode B
    └── style = ...
```

The component definition itself remains immutable.

---

## RenderNode Identity

Every RenderNode will have a persistent UUID.

The UUID is generated when the node is created and remains associated with that node throughout its lifetime.

The identity belongs to the RenderNode instance, not to the Component definition.

Therefore:

```text
Button Component
        │
        ├── RenderNode UUID A
        ├── RenderNode UUID B
        └── RenderNode UUID C
```

All three nodes represent the same Component definition while remaining independently identifiable instances.

The UUID will be included in serialized representations and persisted when the render tree is stored.

When a serialized tree is restored, the original RenderNode UUID must be preserved.

---

## Relationship Between RenderNode ID and HTML `id`

The persistent RenderNode UUID will also serve as the default HTML `id` attribute for the rendered component.

The following invariant will therefore be maintained:

```text
RenderNode.id == RenderNode.values["id"]
```

The RenderNode ID is the canonical identity of the node.

The HTML `id` field represents that same identity when the node is rendered.

For example:

```text
RenderNode
├── id = "550e8400-e29b-41d4-a716-446655440000"
└── values
    └── id = "550e8400-e29b-41d4-a716-446655440000"
```

will render as:

```html
<button id="550e8400-e29b-41d4-a716-446655440000">Submit</button>
```

Any mismatch between the RenderNode UUID and its `id` field will be considered invalid.

This invariant must be validated during:

- Node construction.
- Node mutation.
- Deserialization.
- Other operations capable of modifying node identity or the global `id` field.

A mismatch must result in an appropriate validation error rather than being silently corrected.

---

## Node Cloning

Cloning a RenderNode will create a new RenderNode identity.

A cloned node may retain:

- The same component.
- The same field values, subject to identity updates.
- The same style.
- Cloned child structures.

However, the cloned node and all cloned descendants must receive new persistent UUIDs.

For example:

```text
Original
├── id = A
└── Button

Clone
├── id = B
└── Button
```

The cloned node must therefore satisfy:

```text
B != A
```

and:

```text
clone.id == clone.values["id"]
```

This prevents two distinct nodes from sharing an identity.

---

## Recursive Composition

All components participate in the same RenderNode tree.

There will be no separate layout-node hierarchy.

Structural components such as:

```text
Container
Row
Column
Grid
```

are ordinary components and therefore ordinary RenderNodes.

A tree may therefore look like:

```text
Container
├── Heading
├── Text
└── Button
```

More complex structures are composed recursively:

```text
Container
├── Header
│   ├── Image
│   ├── Heading
│   └── Button
│
├── Hero
│   ├── Heading
│   ├── Text
│   └── Button
│
└── Footer
```

The renderer will recursively traverse this tree.

There is no need for a separate `mcms_layouts` application.

---

## Parent and Child Relationships

A RenderNode may contain child RenderNodes.

At runtime, a node may maintain a reference to its parent to facilitate tree manipulation.

A RenderNode may have only one parent.

The serialized representation will primarily represent the hierarchy through child relationships rather than serializing redundant parent references.

This ensures that the tree has a single unambiguous structural representation.

---

## Tree Manipulation

`mcms_render` will provide operations for manipulating RenderNode trees.

These may include:

```text
add child
insert child
remove child
replace child
move child
```

Tree manipulation must preserve the structural invariants of the RenderNode tree.

In particular:

- A node cannot have multiple parents.
- A node cannot become its own ancestor.
- Node identity must remain unique within the tree.
- The RenderNode ID and HTML `id` field must remain synchronized.

The exact API for tree manipulation will be defined during implementation.

---

## Serialization

Serialization belongs to `mcms_render`, not `mcms_components`.

A Component definition describes what a component is and therefore does not need to contain runtime serialization state.

A RenderNode tree, on the other hand, represents mutable runtime state and must be serializable.

A serialized RenderNode will contain enough information to reconstruct the tree, including:

- RenderNode UUID.
- Component identifier.
- Component field values.
- Instance-level style.
- Serialized child nodes.

A conceptual representation is:

```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "component": "button",
  "values": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "value": "Submit",
    "type": "submit"
  },
  "style": {},
  "children": []
}
```

Serialization must preserve RenderNode identity.

Deserialization must validate the resulting tree and its invariants.

---

## Rendering

`mcms_render` will provide a renderer capable of recursively traversing the RenderNode tree.

Conceptually:

```text
Renderer
    │
    ▼
RenderNode
    │
    ├── Resolve Component
    ├── Resolve Values
    ├── Resolve Style
    ├── Render HTML Element
    └── Render Children Recursively
```

For a tree:

```text
Container
├── Heading
└── Button
```

the renderer will effectively perform:

```text
render(Container)
    ├── render(Heading)
    └── render(Button)
```

The resulting HTML will be assembled from the rendered component and its recursively rendered children.

The RenderNode itself will not contain HTML rendering logic.

---

## Dynamic Content

The RenderNode architecture will be designed to accommodate dynamic content, but dynamic content resolution will not be fully implemented as part of this decision.

The architecture must not assume that all RenderNode values will permanently be simple Python literals.

Future values may include concepts such as:

```text
Static value
Dynamic binding
Content reference
Expression
```

For example, a future component could obtain its heading from a content object:

```text
Heading
    value → blog.title
```

The exact dynamic-content architecture will be decided separately once the core RenderNode system has been established.

---

## Component Templates

Reusable compositions of components will be treated as **component templates**, rather than as a separate kind of component.

A template may eventually represent a reusable RenderNode composition such as:

```text
Card Template
└── Container
    ├── Image
    ├── Heading
    ├── Text
    └── Button
```

Templates are intentionally outside the scope of the initial `mcms_render` implementation.

The RenderNode architecture must nevertheless be capable of supporting templates in the future.

When a template is instantiated, its resulting RenderNodes must receive independent persistent identities.

---

## Pages

Pages will eventually use RenderNode trees as their published composition.

A page may therefore be represented as:

```text
Page
└── RenderNode
    └── Container
        ├── Header
        ├── Hero
        ├── Content
        └── Footer
```

Page-specific concerns such as:

- URLs.
- SEO.
- Permissions.
- Revisions.
- Publishing.
- Routing.

remain the responsibility of `mcms_pages` and are outside the scope of `mcms_render`.

---

## Responsibilities

The responsibilities of the relevant applications are therefore:

```text
mcms_components
    Defines what can be rendered.

mcms_design
    Defines how components are styled.

mcms_render
    Defines how component instances are composed,
    persisted and rendered.

mcms_templates
    Defines reusable component compositions.

mcms_pages
    Defines routable and publishable compositions.
```

The resulting architectural relationship is:

```text
                         mcms_design
                              │
                              │ styles
                              ▼
mcms_components ───────► mcms_render
      │                       │
      │ definitions           │ RenderNode tree
      │                       │
      ▼                       ▼
  Component              Renderer
                              │
                              ▼
                             HTML
```

Future applications can build upon the RenderNode system:

```text
mcms_templates
       │
       ▼
mcms_render
       ▲
       │
mcms_pages
```

---

## Consequences

### Positive

- Provides a single recursive representation for all component composition.
- Eliminates the need for a separate layout tree.
- Keeps component definitions immutable.
- Allows individual component instances to have independent values and styles.
- Provides persistent identity for every rendered component instance.
- Makes runtime tree editing possible.
- Provides a natural representation for database persistence.
- Allows serialized render trees to be restored without losing node identity.
- Establishes a foundation for component templates.
- Allows pages and templates to use the same underlying composition model.
- Keeps `mcms_components` focused on defining renderable building blocks.
- Keeps page-specific concerns outside the rendering system.

### Negative

- The RenderNode system introduces an additional layer between component definitions and HTML.
- Tree mutation requires structural invariants to be maintained.
- Persistent node identity requires careful handling when cloning and deserializing trees.
- Rendering requires recursive traversal of the tree.
- Dynamic content will require an additional abstraction in the future.
- Persisting complete render trees may require careful versioning as component definitions evolve.

---

## Rejected Alternatives

### Separate Layout Model

A separate layout model or `mcms_layouts` application was considered.

It was rejected because layout structures such as:

```text
Container
Row
Column
Grid
```

are ultimately HTML elements with specific layout behavior and can therefore be represented as ordinary Components.

A separate layout hierarchy would duplicate the RenderNode composition model.

---

### Composite Component Hierarchy

A separate `CompositeComponent` abstraction was considered.

It was rejected because compositions of existing components are better represented as component templates.

A composite component would unnecessarily make composition a special kind of component rather than treating composition as a property of the RenderNode tree.

---

### Runtime-Only Node IDs

Using temporary IDs that disappear after rendering was considered.

It was rejected because persistent identity is necessary for:

- Editing.
- Tree manipulation.
- Instance-level styling.
- Serialization.
- Database persistence.
- Template instantiation.
- Identifying specific component instances.

---

### Separate HTML IDs

Generating an independent HTML `id` unrelated to RenderNode identity was considered.

It was rejected because it would create two identities for the same rendered element.

Instead:

```text
RenderNode.id == values["id"]
```

is maintained as an invariant.

---

## Future Considerations

The following are intentionally left for future architectural decisions:

- Dynamic content bindings.
- Component templates.
- Render tree database models.
- Render tree versioning and migrations.
- Client-side tree editing.
- Advanced renderer implementations.
- Caching.
- Rendering performance optimization.
- Additional output formats.
- Template inheritance.
- Component template parameterization.

These concerns must build upon the RenderNode architecture rather than introducing parallel composition models.
