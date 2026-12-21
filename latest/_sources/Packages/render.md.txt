# mcms.render

Turns a render tree (a page's or layout's components) into HTML.

## Responsibilities

- `RenderNode`: one component instance: component id, values, style, data
  context, and a permanent id (also its `id` value).
- `RenderTree`: the nodes and their parent/child order. It is the only owner of
  structure and checks it (`validate()`); `validate_values(registry, node_ids)`
  checks node values against their components.
- `RenderTreeSerializer`: the versioned JSON format of trees, styles included.
- `Renderer`: renders a tree with a design context, request data and CSRF token.
  With an `image_lookup` (the runtime passes the file library), an `<img>`
  whose `src` is a library file also gets `srcset`, `sizes`, `width`,
  `height`, the file's alt text when its own is empty, and its focal point
  (`--mcms-focal`); each URL is looked up once per render, and a failed
  lookup leaves the image as it is.
  With `sections` (a `SectionLookup`, passed to `render()`), a
  `shared_section` element shows the section's tree inside it, rendered with
  the data every element starts with (URL, query, viewer), not the page's;
  a section inside a section is left out ([ADR-019](../Architecture/Architecture-Decision-Records/ADR-019-Shared-Sections.md)).
  With `menus` (a `MenuLookup`), a `menu` element shows the menu's links
  (`mcms.render.menus`), the request's path marked as the current page and
  links the viewer may not see left out ([ADR-020](../Architecture/Architecture-Decision-Records/ADR-020-Menus.md)).

## Safety

- Text and attribute values are HTML-escaped, once, after data is resolved.
- Attributes are always quoted.
- URL attributes (`href`, `src`, `action`, `formaction`, `poster`, `cite`,
  `data`, `srcset`) never get a `javascript:`, `vbscript:` or `data:` URL,
  however it is written (`JaVa\tScript:`); `data:image/…` (not SVG) is
  allowed where images load. The check (`mcms.render.safety`) runs after
  data is resolved, so it covers values from the database too.
- The CSRF token of forms belongs to one render call.

## When something fails

The renderer does not stop at the first problem.

| Problem | Result | Event code |
| --- | --- | --- |
| The tree's structure is broken (cycle, missing root, orphan) | `RenderTreeValidationError`; the runtime answers 500 with an error id | `render.tree_invalid` |
| A node's component is not installed | The node and its children are left out | `render.component_unknown` |
| A node's values do not match its component | Left out | `render.node_invalid` |
| A node raises while rendering | Left out | `render.node_failed` |
| A style cannot be compiled | Node rendered without the style | `render.style_failed` |
| An attribute's data cannot be resolved | Attribute left out | `render.attribute_unresolved` |
| A URL attribute would run code (`javascript:`, `vbscript:`, `data:`) | Attribute left out | `render.attribute_unsafe` |
| Content data cannot be resolved | Content left empty | `render.content_unresolved` |
| A data context (query) fails | Parent's data used | `render.data_context_failed` |

What replaces a node that is left out depends on the mode passed to
`Renderer.render(..., mode=...)`:

| `RenderMode` | Used by | Shows |
| --- | --- | --- |
| `PUBLIC` (default) | Public pages | Nothing; with `DEBUG`, an HTML comment with the error id |
| `EDITOR` | Editor canvas | A placeholder `div.mcms-render-error` with the node's `id`, so the editor can select it, and the message |
| `STRICT` | Tests and checks | The exception is raised |

Every problem is an event (see [core](core.md#events)) with the node and
component ids, logged to the `mcms.events` logger with its error id.

## Dependencies

`mcms.core`, `mcms.components`, `mcms.content`, `mcms.data`, `mcms.design`,
and the `ImageDetails` type of `mcms.files` (the lookup itself is passed in).

## Development

```bash
uv run pytest tests/render
```
