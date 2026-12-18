# ADR-012: Template Architecture

**Status:** Accepted  
**Date:** 2026-08-19  
**Decision Type:** Architecture  
**Scope:** `mcms.templates`

## Context

MCMS requires a mechanism for defining reusable compositions of components.

Examples include:

- Hero sections
- Cards
- Navigation sections
- Contact forms
- Pricing sections
- Complete page structures
- Other reusable component compositions

The existing MCMS rendering architecture is based on `RenderNode` and `RenderTree`.

A `RenderTree` is the runtime representation of a composition. It owns the collection of `RenderNode`s and is responsible for maintaining relationships between nodes through its node registry and parent/child adjacency structures.

A `RenderNode` does not know its children or parent directly. The `RenderTree` owns these relationships.

Because templates fundamentally represent reusable compositions, introducing an independent template-tree representation would duplicate concepts already provided by `mcms.render`.

The architecture therefore needs to establish:

1. What a template is.
2. How a template is represented in memory.
3. How a template is instantiated.
4. How templates interact with pages and render trees.
5. Whether templates can contain other templates.
6. What happens to template structure after it is inserted into a page.

---

## Decision

### 1. Templates are built on `RenderTree`

A template is represented by a `TemplateDefinition` containing exactly one `RenderTree`.

```text
TemplateDefinition
├── identifier
├── name
├── kind
├── description
└── RenderTree
    └── RenderNodes
```

mcms.templates does not introduce a separate tree or node representation.

The existing RenderNode and RenderTree implementations in mcms.render remain the authoritative representation of component composition.

### 2. Templates contain only components

A template's RenderTree contains ordinary RenderNodes referencing registered MCMS components.

Templates are not themselves RenderNodes.

There is therefore no TemplateNode or equivalent abstraction.

Example:

TemplateDefinition
└── RenderTree
└── Row
├── Column
│ ├── Heading
│ ├── Text
│ └── Button
└── Image

The tree contains only component nodes.

### 3. Template composition is not supported

Templates cannot contain other templates.

A template cannot reference another template as part of its RenderTree.

The following is explicitly not supported:

Template A
└── Template B
└── Template C

There is no template dependency graph and no recursive template-resolution mechanism.

This avoids unnecessary complexity around:

- Nested template references
- Template dependency management
- Recursive template expansion
- Circular template dependencies
- Template version propagation
- Runtime template resolution

Templates remain simple reusable compositions of components.

### 4. Template instantiation produces an ordinary RenderTree

Instantiating a template produces an independent clone of its RenderTree.

TemplateDefinition
│
│ instantiate()
▼
RenderTree

The resulting tree has no requirement to retain a reference to the originating template.

The instantiated tree is an ordinary RenderTree and can be manipulated independently.

### 5. RenderTree.clone() provides the basis for instantiation

Template instantiation relies on RenderTree.clone().

RenderTree.clone():

Clones every RenderNode.
Generates new identifiers for the cloned nodes.
Maintains the mapping between original and cloned node identifiers.
Reconstructs parent/child relationships using the cloned identifiers.
Produces an independent RenderTree.

Because RenderNodes do not own their children, cloning is performed at the RenderTree level.

The original tree's relationships are reconstructed using the new node identifiers.

### 6. Templates are immutable definitions

TemplateDefinition is treated as the canonical definition of a reusable template.

Its metadata is immutable.

The template's RenderTree represents the canonical composition from which instances are created.

A template should not be modified through an instantiated tree.

The conceptual relationship is:

Template
│
├── canonical RenderTree
│
└── instantiate()
│
├── RenderTree instance A
├── RenderTree instance B
└── RenderTree instance C

Each instance is independent.

### 7. RenderTree.insert_tree() provides tree composition

RenderTree provides an operation for absorbing another RenderTree into an existing tree.

Conceptually:

tree.insert_tree(
parent_id=parent_id,
tree=other_tree,
)

The root of the supplied tree becomes a direct child of the specified parent.

For example:

Main Tree

A
├── B
└── C

and:

Other Tree

X
├── Y
└── Z

becomes:

A
├── B
│ └── X
│ ├── Y
│ └── Z
└── C

The inserted tree is cloned before being incorporated into the destination tree.

Therefore:

The source tree remains unchanged.
No RenderNode instances are shared between the trees.
All inserted nodes receive new identifiers.
The resulting nodes belong entirely to the destination RenderTree.

RenderTree.add_child() remains responsible for registering nodes and maintaining parent/child relationships.

### 8. Templates are absorbed into page trees during authoring

Templates are considered authoring-time reusable blueprints.

When a template is selected in the editor, it is instantiated and inserted into the page's RenderTree.

Template
│
│ instantiate()
▼
RenderTree
│
│ insert_tree()
▼
Page RenderTree

Once inserted, the template's components become ordinary nodes in the page's RenderTree.

The page does not retain a mandatory template reference.

### 9. A page ultimately contains one RenderTree

A page's composition is represented by a single RenderTree.

Templates used to construct the page are absorbed into that tree.

For example:

Page
└── RenderTree
├── Header
├── Hero
│ ├── Heading
│ ├── Text
│ └── Button
├── Features
├── Testimonials
└── Footer

Even if the page was initially constructed using several templates:

Header Template
Hero Template
Features Template
Testimonials Template
Footer Template

the final page contains only component RenderNodes.

## Consequences

### Positive

- Reuses the existing rendering architecture

- Templates do not duplicate the RenderNode/RenderTree model.

- Simple runtime model. The renderer only needs to understand RenderTree and RenderNode. It does not need to understand templates.

- Simple page persistence. A page can eventually be persisted as one serialized RenderTree without maintaining template dependencies.

- Template changes do not unexpectedly modify pages. Once a template has been instantiated and inserted into a page, the resulting nodes belong to that page.

- Changing the original template does not automatically modify existing pages. No template dependency graph

- The system avoids the complexity of nested template resolution and dependency management.

- Clear ownership. A RenderNode belongs to exactly one RenderTree. RenderTree.insert_tree() preserves this invariant by cloning the source tree before insertion.

### Negative

Template updates are not automatically propagated

- If a template is changed after being used to construct a page, existing pages do not automatically receive those changes. Updating a page requires explicitly inserting or applying the updated template.

- Some duplication is intentional

- The same template composition may exist independently in the template definition or in One or more instantiated page trees. This duplication is intentional because templates are authoring-time blueprints rather than live runtime dependencies.

- Template provenance is not retained by default. After insertion, the page tree does not inherently know which nodes originated from which template. If future editor features require provenance, that should be introduced explicitly rather than making template references part of the fundamental RenderTree model.

## Architectural Invariants

### Template invariant

A TemplateDefinition contains exactly one RenderTree.

### Component invariant

A template's RenderTree contains only component RenderNodes.

### No-composition invariant

A template cannot contain another template.

### Instantiation invariant

Instantiating a template produces an independent RenderTree.

### Identity invariant

Every RenderNode created through cloning receives a new UUID.

### Ownership invariant

A RenderNode belongs to exactly one RenderTree.

### Page invariant

A page's composition is represented by a single RenderTree.

### Absorption invariant

When a template is used to construct a page, its instantiated nodes are absorbed into the page's RenderTree.

## Persistence boundary

Templates and pages may both be serialized using the existing RenderTreeSerializer architecture without introducing a second tree representation.

Resulting Architecture
mcms.templates
│
│
TemplateDefinition
│
│ owns
▼
RenderTree
│
│ contains
▼
RenderNodes
│
│ reference
▼
ComponentRegistry

TemplateDefinition
│
│ instantiate()
▼
cloned RenderTree
│
│ insert_tree()
▼
Page RenderTree
│
├── Component
├── Component
├── Component
└── Component

The core architectural principle is:

Templates are reusable authoring-time blueprints composed entirely of components. They are instantiated into ordinary RenderTrees, and when used to construct a page, their nodes are absorbed into the page's single RenderTree. Templates are never nested inside other templates or retained as runtime composition dependencies.
