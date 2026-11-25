# MCMS Templates

`mcms_templates` provides reusable, authoring-time blueprints made from MCMS components. A template is represented by a `TemplateDefinition` containing exactly one `RenderTree`.

Templates reuse the render-tree model; they do not introduce a separate node or tree architecture.

## Responsibilities

- Define and manage template definitions and their metadata.
- Represent each template using one `RenderTree`.
- Instantiate templates as independent cloned render trees.
- Provide reusable component compositions for authoring workflows.
- Support serialization and persistence through the existing render-tree serialization architecture.

## Template definition

A template definition contains metadata and one render tree:

```text
TemplateDefinition
├── identifier
├── name
├── kind
├── description
└── RenderTree
    └── RenderNodes
```

The tree contains ordinary component `RenderNode` objects. Templates are not themselves render nodes, and there is no `TemplateNode`.

## Template rules

### Templates contain only components

A template's tree contains ordinary component nodes referencing registered MCMS components.

### Templates cannot contain other templates

Template composition and nested template references are not supported. This avoids template dependency graphs, recursive expansion, and circular references.

### Templates are immutable definitions

The canonical template definition is treated as immutable. Instantiation produces an independent tree that can be modified without changing the source template.

### Instantiation clones the tree

Template instantiation relies on `RenderTree.clone()`. Cloned nodes receive new identifiers, and their relationships are reconstructed using the cloned identifiers.

### Templates are absorbed into page trees

During authoring, a selected template is instantiated and inserted into the page's `RenderTree`. The template's nodes become ordinary page-owned nodes. The page does not retain a mandatory live template reference.

A page ultimately contains one `RenderTree`.

## Composition example

```text
TemplateDefinition
       |
       | instantiate()
       v
Independent RenderTree
       |
       | insert_tree()
       v
Page RenderTree
```

`RenderTree.insert_tree()` clones the supplied tree before inserting it. The source tree remains unchanged, nodes are not shared between trees, and inserted nodes receive new identities.

## Architectural integrations

| Package | Relationship |
|---|---|
| `mcms_core` | Shared registry and exception infrastructure |
| `mcms_render` | Authoritative `RenderTree`, `RenderNode`, clone, and insertion operations |
| `mcms_components` | Components referenced by template render nodes |
| `mcms_plugins` | Plugin packages may provide JSON RenderTree template definitions |

## Persistence

Templates and pages may both be serialized using the existing RenderTree serializer architecture. A separate template-tree representation is not required.

## Application configuration

The template ADR does not define a global templates directory or an `apps` variable. Document the actual template storage/loading configuration from the implementation rather than assuming a path.

## Dependencies

### Architectural integrations

`mcms_render` is the central architectural dependency because templates are built directly on its tree representation. Other integrations describe authoring and extension workflows.

### Python distribution dependencies

All MCMS Packages rely on django

## Development

```bash
uv run pytest packages/mcms-templates/tests
```

Run Ruff and mypy using the repository's configured commands.
