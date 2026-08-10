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

Each instance may have different values, styles, positions and relationships within the page.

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

The architecture should provide these capabilities without introducing separate models for layouts, composite components, page layouts or other concepts that can already be represented by a component tree.

---

## Decision

`django-mcms` will use a **RenderNode tree** as the fundamental representation of runtime component composition.

The `mcms_render` package will own the render tree and the runtime representation of component instances.

Every component instance in the tree will be represented by a `RenderNode`.

The architecture will distinguish between:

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
        └── style
```

The `RenderTree` is responsible for composing these nodes:

```text
RenderTree
├── RenderNode
├── RenderNode
├── RenderNode
└── ...
```

The tree itself maintains the relationships between nodes rather than requiring nodes to maintain references to their parents or children.

---

## RenderNode

A `RenderNode` represents a single runtime instance of an MCMS component.

A RenderNode contains component-instance state, including:

- A persistent UUID.
- A reference to the component it represents.
- Component field values.
- Instance-level style overrides.

A RenderNode does **not** own its position within a render tree.

It therefore does not maintain:

- A parent reference.
- A list of child references.
- Structural relationships with other RenderNodes.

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
)
```

The exact Python implementation is intentionally left to the implementation phase.

The distinction between RenderNode and RenderTree is therefore:

```text
RenderNode
    Represents component-instance state.

RenderTree
    Represents the structure and relationships between
    component instances.
```

This separation ensures that structural mutations are always controlled by the RenderTree.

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
- Tree operations that modify node identity.
- Deserialization.
- Other operations capable of modifying the global `id` field.

A mismatch must result in an appropriate validation error rather than being silently corrected.

---

## Node Cloning

Cloning a RenderNode will create a new RenderNode identity.

A cloned node may retain:

- The same component.
- The same field values, subject to identity updates.
- The same style.

However, the cloned node and all cloned descendants must receive new persistent UUIDs when a subtree is cloned.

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

Structural relationships of cloned nodes will be established by the `RenderTree` rather than by the nodes themselves.

This prevents two distinct nodes from sharing an identity while keeping structural ownership within the tree.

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

The renderer will recursively traverse the relationships maintained by the RenderTree.

There is no need for a separate `mcms_layouts` application.

---

## RenderTree

`RenderTree` is the aggregate responsible for the complete structural representation of a collection of RenderNodes.

The RenderTree owns:

- RenderNode registration.
- Node identity lookup.
- Parent relationships.
- Child relationships.
- Child ordering.
- Root-node management.
- Structural validation.
- Tree manipulation.
- Tree serialization and deserialization.
- Persistence boundaries for the render tree.

The RenderNode itself remains unaware of its position in the tree.

The conceptual structure is:

```text
RenderTree
│
├── nodes
│
├── parent
│
├── children
│
└── root
```

---

## Node Registry

The RenderTree maintains a registry of all nodes belonging to the tree.

Conceptually:

```python
nodes: dict[UUID, RenderNode]
```

For example:

```text
nodes
──────────────────────────────
A → RenderNode
B → RenderNode
C → RenderNode
D → RenderNode
```

This allows direct lookup of a node by its persistent UUID.

Node lookup therefore does not require traversal of the tree.

```python
tree.nodes[node_id]
```

is an O(1) lookup.

Node UUIDs must be unique within a RenderTree.

---

## Parent Relationships

The RenderTree maintains a parent index:

```python
parent: dict[UUID, UUID | None]
```

For example:

```text
parent
──────────────────────────────
A → None
B → A
C → A
D → A
```

The root node has no parent.

Every other node must have exactly one parent.

The parent index allows parent lookup in O(1) time:

```python
tree.parent[node_id]
```

A RenderNode does not need to store a direct reference to its parent.

This prevents structural relationships from being distributed across multiple objects.

---

## Child Relationships

The RenderTree maintains an ordered child index:

```python
children: dict[UUID, list[UUID]]
```

For example:

```text
children
──────────────────────────────
A → [B, C, D]
B → []
C → []
D → []
```

The order of IDs in the list is significant.

It represents the order in which child nodes are intended to appear in the rendered output.

Therefore:

```text
A → [B, C, D]
```

is different from:

```text
A → [D, B, C]
```

The child index is therefore both a relationship structure and an ordering structure.

---

## RenderTree as the Structural Authority

All structural relationships between RenderNodes must be managed by the RenderTree.

Structural operations must therefore be performed through the tree rather than directly manipulating RenderNode relationships.

Examples include:

```text
add node
add child
insert child
remove node
remove child
replace node
move node
reorder children
```

A RenderNode does not expose operations such as:

```python
node.children.append(...)
node.parent = ...
```

because it does not own those relationships.

Instead, operations are performed through the RenderTree:

```python
tree.add_child(parent_id, child_id)
tree.remove_child(parent_id, child_id)
tree.move_node(node_id, new_parent_id)
tree.reorder_children(parent_id, ...)
```

The exact API will be determined during implementation.

This ensures that every structural mutation passes through a single authority capable of maintaining all tree invariants.

---

## Tree Invariants

The RenderTree must maintain the following invariants.

### Unique Node Identity

Every node ID must be unique within the tree.

```text
node.id ∈ unique(tree.nodes)
```

### Valid Node Registry

Every ID referenced by the parent or child indexes must exist in the node registry.

```text
children[parent_id]
    references only IDs present in nodes
```

and:

```text
parent[child_id]
    references only IDs present in nodes
```

### Single Parent

Every non-root node must have exactly one parent.

```text
parent[node_id] = parent_id
```

### Root

The root node must not have a parent.

```text
parent[root_id] is None
```

### Bidirectional Relationship Consistency

If:

```text
parent[B] = A
```

then:

```text
B ∈ children[A]
```

Likewise, if:

```text
B ∈ children[A]
```

then:

```text
parent[B] = A
```

### No Cycles

A node cannot become its own ancestor.

The tree must always remain acyclic.

### Ordering

The order of child IDs in:

```python
children[parent_id]
```

must represent the authoritative rendering order.

### ID Synchronization

Every node must satisfy:

```text
node.id == node.values["id"]
```

These invariants must be maintained after every structural operation and validated when appropriate.

---

## Tree Manipulation

`mcms_render` will provide operations for manipulating RenderNode trees.

These may include:

```text
add node
add child
insert child
remove node
remove child
replace node
move node
reorder children
```

Tree manipulation must preserve all structural invariants.

For example, moving a node:

```text
A
├── B
└── C

D
└── E
```

so that `C` becomes a child of `D` results in:

```text
A
└── B

D
├── E
└── C
```

The relevant indexes change from:

```text
parent[C] = A

children[A] = [B, C]
children[D] = [E]
```

to:

```text
parent[C] = D

children[A] = [B]
children[D] = [E, C]
```

The RenderNode representing `C` itself does not need to change.

---

## Editor Access and Performance

The RenderTree's indexed representation is intentionally designed to support visual editors and frequent tree manipulation.

The primary operations are expected to have the following characteristics:

| Operation             |            Complexity |
| --------------------- | --------------------: |
| Get node by ID        |                  O(1) |
| Get parent            |                  O(1) |
| Get children          |                  O(1) |
| Add node              |                  O(1) |
| Find node by ID       |                  O(1) |
| Get siblings          | O(1) to retrieve list |
| Find sibling position |                  O(n) |
| Remove child          |                  O(n) |
| Move node             |                  O(n) |
| Reorder children      |                  O(n) |
| Traverse entire tree  |                  O(n) |

The ordered child list is intentionally implemented as a normal ordered collection rather than introducing a more complex data structure prematurely.

If profiling later demonstrates that very large trees require more efficient sibling reordering, the internal representation may be optimized without changing the external RenderTree abstraction.

---

## Recursive Traversal

The RenderTree provides the structure required for recursive traversal.

For:

```text
Container
├── Heading
└── Button
```

the renderer can perform:

```text
render(Container)
    ├── get children(Container)
    ├── render(Heading)
    └── render(Button)
```

The renderer does not need to follow Python object references between nodes.

Instead, it resolves relationships through the RenderTree.

This makes the tree structure explicit and deterministic.

---

## Serialization and Persistence

Serialization belongs to `mcms_render`, not `mcms_components`.

A Component definition describes what a component is and therefore does not contain runtime serialization state.

A RenderNode contains component-instance state.

A RenderTree contains both the node collection and the structural relationships between those nodes.

Therefore, **the RenderTree is the serialization and persistence boundary for the render tree**.

A serialized RenderTree must contain enough information to reconstruct:

- RenderNode identities.
- Component references.
- Component field values.
- Instance-level styles.
- Root-node identity.
- Parent/child relationships.
- Child ordering.

A conceptual representation is:

```json
{
  "root": "550e8400-e29b-41d4-a716-446655440000",
  "nodes": {
    "550e8400-e29b-41d4-a716-446655440000": {
      "component": "container",
      "values": {
        "id": "550e8400-e29b-41d4-a716-446655440000"
      },
      "style": {}
    },
    "8f14e45f-ea3f-4f3c-8c8c-123456789abc": {
      "component": "button",
      "values": {
        "id": "8f14e45f-ea3f-4f3c-8c8c-123456789abc",
        "value": "Submit"
      },
      "style": {}
    }
  },
  "children": {
    "550e8400-e29b-41d4-a716-446655440000": [
      "8f14e45f-ea3f-4f3c-8c8c-123456789abc"
    ]
  }
}
```

The exact serialization schema will be determined during implementation.

The important architectural principle is that the tree is serialized as a **graph of node identities and relationships**, rather than recursively embedding child objects inside each RenderNode.

Deserialization must reconstruct the RenderTree and validate all structural invariants.

---

## Database Persistence

The RenderTree is also the conceptual persistence boundary for a render composition.

The internal representation should remain independent of a specific database implementation.

A future persistence implementation may represent the tree using structures equivalent to:

```text
render_nodes
────────────────────────
id
component
values
style
```

and:

```text
render_node_relationships
────────────────────────
parent_id
child_id
position
```

The ordered relationship representation maps naturally to the RenderTree's child index:

```python
children[parent_id] = [child_id_1, child_id_2, child_id_3]
```

The persistence layer must preserve node identity and child ordering.

The exact database schema is outside the scope of this ADR.

---

## Rendering

`mcms_render` will provide a renderer capable of traversing a RenderTree and converting its nodes into HTML.

Conceptually:

```text
Renderer
    │
    ▼
RenderTree
    │
    ▼
RenderNode
    │
    ├── Resolve Component
    ├── Resolve Values
    ├── Resolve Style
    ├── Render HTML Element
    └── Traverse Children
```

For:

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

The RenderTree will not contain HTML rendering logic.

Rendering is the responsibility of the Renderer.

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

A template may eventually represent a reusable RenderTree composition such as:

```text
Card Template
└── Container
    ├── Image
    ├── Heading
    ├── Text
    └── Button
```

Templates are intentionally outside the scope of the initial `mcms_render` implementation.

The RenderTree architecture must nevertheless be capable of supporting templates in the future.

When a template is instantiated, its resulting RenderNodes must receive independent persistent identities.

---

## Pages

Pages will eventually use RenderTrees as their published composition.

A page may therefore be represented as:

```text
Page
└── RenderTree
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
      │ definitions           │ RenderTree
      │                       │
      ▼                       ▼
  Component              Renderer
                              │
                              ▼
                             HTML
```

Future applications can build upon the RenderTree system:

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
- Separates component-instance state from structural relationships.
- Gives `RenderTree` complete authority over tree integrity.
- Prevents callers from bypassing tree invariants through direct node relationship manipulation.
- Provides individual component instances with independent values and styles.
- Provides persistent identity for every rendered component instance.
- Makes runtime tree editing possible.
- Provides O(1) node lookup by UUID.
- Provides O(1) parent lookup.
- Provides O(1) child-list lookup.
- Preserves explicit sibling ordering.
- Provides a natural representation for database persistence.
- Allows serialized render trees to be restored without losing node identity.
- Establishes a foundation for component templates.
- Allows pages and templates to use the same underlying composition model.
- Keeps `mcms_components` focused on defining renderable building blocks.
- Keeps page-specific concerns outside the rendering system.

### Negative

- The RenderNode/RenderTree separation introduces an additional abstraction between component definitions and HTML.
- Structural queries require access to the RenderTree rather than being directly available on RenderNode instances.
- Tree mutation requires structural invariants to be maintained.
- Persistent node identity requires careful handling when cloning and deserializing trees.
- Ordered child lists make some reordering and removal operations O(n).
- Rendering requires recursive traversal of the RenderTree.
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

are ultimately components with specific layout behavior and can therefore be represented as ordinary RenderNodes.

A separate layout hierarchy would duplicate the RenderTree composition model.

---

### Composite Component Hierarchy

A separate `CompositeComponent` abstraction was considered.

It was rejected because compositions of existing components are better represented as component templates.

A composite component would unnecessarily make composition a special kind of component rather than treating composition as a property of the RenderTree.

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

### Parent and Child References on RenderNode

An alternative was to allow each RenderNode to maintain:

```python
node.parent
node.children
```

This was rejected as the primary architecture.

Although direct references make simple tree traversal convenient, they distribute structural ownership across individual nodes.

This introduces several disadvantages:

- Structural mutations can bypass the tree's invariants.
- Parent and child relationships must be kept synchronized.
- Node objects become responsible for structural state in addition to component-instance state.
- Serialization requires deciding how to represent or exclude redundant object references.
- Moving nodes requires mutating multiple object relationships.
- Editor operations become dependent on maintaining a potentially interconnected object graph.

Instead, `RenderTree` owns structural relationships.

RenderNodes contain component-instance state, while RenderTree contains the structure.

---

### Deriving Parent Relationships

An alternative was to maintain only:

```python
children: dict[UUID, list[UUID]]
```

and derive the parent of a node by searching the child lists.

This was rejected because parent lookup would require traversing potentially large portions of the tree.

The RenderTree therefore maintains both:

```python
parent: dict[UUID, UUID | None]
```

and:

```python
children: dict[UUID, list[UUID]]
```

The two indexes are maintained together and validated for consistency.

---

### Recursive Child Embedding

An alternative serialization model was to embed child RenderNodes recursively:

```json
{
  "id": "...",
  "component": "container",
  "children": [
    {
      "id": "...",
      "component": "button",
      "children": []
    }
  ]
}
```

This was not selected as the canonical internal representation.

The RenderTree instead maintains a flat node registry and explicit relationships:

```text
nodes
children
parent
```

This provides efficient node lookup and makes structural operations such as moving and reordering nodes straightforward.

A recursive representation may still be supported as an external serialization format if it proves useful, provided it can be converted to and from the canonical RenderTree representation without losing identity or ordering.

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
- Alternative serialized representations.
- Large-tree performance optimizations.

These concerns must build upon the RenderTree architecture rather than introducing parallel composition models.
