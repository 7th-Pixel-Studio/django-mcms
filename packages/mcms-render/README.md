# MCMS Render

`mcms_render` provides the canonical runtime representation and rendering pipeline for MCMS compositions. It resolves component definitions into `RenderNode` objects, manages their structure through `RenderTree`, and renders the resolved tree into an output format.

## Responsibilities

- Define `RenderNode` and `RenderTree`.
- Resolve component definitions into render nodes.
- Maintain node identity and parent/child relationships.
- Provide tree operations such as cloning, insertion, traversal, and structural manipulation.
- Enforce render-tree invariants.
- Serialize and deserialize render trees through the established serialization boundary.
- Render resolved trees without depending on component registries, page definitions, or storage mechanisms.
- Provide the basis for future rendering backends.

## RenderNode

A `RenderNode` represents one component instance in the runtime tree. It contains its identity, component reference, component values, and instance-level styling information as defined by the render model.

A node does not directly own its parent or children. Those relationships are managed by the containing `RenderTree`.

The node's persistent UUID is also the HTML `id` identity. The architecture does not maintain a separate HTML ID.

## RenderTree

`RenderTree` is the structural authority. It owns a flat node registry and explicit relationship indexes rather than recursively embedding child nodes.

Conceptually:

```text
RenderTree
├── nodes
├── children
└── parent
```

The child adjacency mapping and parent mapping are maintained consistently. The tree controls registration, ordering, cloning, insertion, and structural validation.

## Tree invariants

A valid tree maintains:

- Unique node identity.
- Valid node registry entries.
- A single parent at most for each node.
- A valid root.
- Consistent parent/child relationships.
- No cycles.
- Deterministic child ordering.
- Synchronized node identity fields.

Tree operations must preserve these invariants.

## Cloning and composition

Cloning occurs at the `RenderTree` level. Cloned nodes receive new UUIDs, and relationships are reconstructed using the old-to-new identifier mapping.

`RenderTree.insert_tree()` clones the source tree before inserting it into the destination. The source remains unchanged, no node instances are shared, and inserted nodes belong to the destination tree.

## Rendering pipeline

```text
Component definitions
        |
        v
Component resolver
        |
        v
RenderTree / RenderNode
        |
        v
Renderer
        |
        v
Output (initially HTML)
```

The renderer operates on the resolved RenderTree. It does not perform component registry lookup, data-source lookup, or page persistence operations.

Dynamic data resolution occurs before rendering. The renderer receives resolved values and does not query data sources.

## Templates and pages

`mcms_templates` represents a reusable template as a `TemplateDefinition` containing one `RenderTree`. Instantiation clones that tree. When used during authoring, the instantiated nodes are inserted into a page's tree.

A page ultimately contains one `RenderTree`; template definitions are not runtime nested nodes.

## Architectural integrations

| Package / system | Relationship |
|---|---|
| `mcms_core` | Shared infrastructure and exception conventions |
| `mcms_components` | Supplies component definitions that are resolved into render nodes |
| `mcms_data` | Resolves data before rendering |
| `mcms_design` | Supplies resolved visual styles and CSS compilation |
| `mcms_templates` | Uses RenderTree as the template composition representation |
| `mcms_pages` | Uses one RenderTree for page composition |

## Scope boundaries

`mcms_render` does not own individual component business logic, page persistence, template definition storage, data-source retrieval, or file storage. It owns the runtime tree and rendering responsibilities.

The ADRs discuss future output backends such as JSON, PDF, email, and native application renderers, but HTML is the initial rendering target. Additional backends should consume the same tree rather than introduce parallel component composition models.

## Application configuration

The supplied render ADRs do not name a global render setting or `apps` path. Document any application-level renderer configuration using the actual host-application source.

## Dependencies

### Architectural integrations

The renderer consumes resolved component and data structures. The integration table does not necessarily represent direct Python dependencies; verify the actual dependency graph in `pyproject.toml`.

### Python distribution dependencies

All MCMS Packages rely on django

## Development

```bash
uv run pytest packages/mcms-render/tests
```

Run Ruff and mypy using the repository's configured commands.
